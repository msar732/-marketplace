from typing import Dict, Any
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Prefetch
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.http import HttpRequest, HttpResponse, Http404
from django.views.decorators.http import require_http_methods
from django.views.decorators.cache import cache_page
import logging

from .forms import NewItemForm, EditItemForm
from .models import Category, Item

logger = logging.getLogger(__name__)


@cache_page(60 * 5)  # Cache for 5 minutes
def browse(request: HttpRequest) -> HttpResponse:
    """
    Browse items with search, filtering, and pagination.
    
    Args:
        request: HTTP request object
        
    Returns:
        HttpResponse: Rendered browse page
    """
    try:
        query = request.GET.get('query', '').strip()
        category_id = request.GET.get('category', 0)
        sort_by = request.GET.get('sort', 'newest')  # newest, oldest, price_low, price_high
        page = request.GET.get('page', 1)
        
        # Get categories with prefetch for better performance
        categories = Category.objects.prefetch_related('items').all()
        
        # Base queryset with optimizations
        items = Item.objects.select_related('category', 'created_by').filter(is_sold=False)
        
        # Apply category filter
        if category_id and category_id != '0':
            try:
                category_id = int(category_id)
                items = items.filter(category_id=category_id)
            except (ValueError, TypeError):
                logger.warning(f"Invalid category_id provided: {category_id}")
                category_id = 0
        
        # Apply search filter
        if query:
            items = items.filter(
                Q(name__icontains=query) | 
                Q(description__icontains=query) |
                Q(category__name__icontains=query)
            )
        
        # Apply sorting
        sort_options = {
            'newest': '-created_at',
            'oldest': 'created_at',
            'price_low': 'price',
            'price_high': '-price',
            'name': 'name',
        }
        items = items.order_by(sort_options.get(sort_by, '-created_at'))
        
        # Pagination
        paginator = Paginator(items, 12)  # Show 12 items per page
        try:
            items_page = paginator.page(page)
        except PageNotAnInteger:
            items_page = paginator.page(1)
        except EmptyPage:
            items_page = paginator.page(paginator.num_pages)
        
        context = {
            'products': items_page,
            'query': query,
            'categories': categories,
            'category_id': int(category_id) if category_id else 0,
            'sort_by': sort_by,
            'total_items': paginator.count,
        }
        
        return render(request, 'item/browse.html', context)
        
    except Exception as e:
        logger.error(f"Error in browse view: {str(e)}")
        messages.error(request, "An error occurred while browsing items.")
        return render(request, 'item/browse.html', {
            'products': [],
            'categories': Category.objects.all(),
            'query': '',
            'category_id': 0,
        })


def detail(request: HttpRequest, pk: int) -> HttpResponse:
    """
    Display item details with related items.
    
    Args:
        request: HTTP request object
        pk: Item primary key
        
    Returns:
        HttpResponse: Rendered detail page
    """
    try:
        # Get item with related data
        item = get_object_or_404(
            Item.objects.select_related('category', 'created_by'),
            pk=pk
        )
        
        # Increment view count (async would be better for performance)
        item.increment_views()
        
        # Get related items efficiently
        related_items = (
            Item.objects
            .select_related('category', 'created_by')
            .filter(category=item.category, is_sold=False)
            .exclude(pk=pk)[:3]
        )
        
        context = {
            'product': item,
            'related_items': related_items,
        }
        
        return render(request, 'item/detail.html', context)
        
    except Http404:
        raise
    except Exception as e:
        logger.error(f"Error in detail view for item {pk}: {str(e)}")
        messages.error(request, "An error occurred while loading the item.")
        return redirect('item:browse')


@login_required
@require_http_methods(["GET", "POST"])
def new(request: HttpRequest) -> HttpResponse:
    """
    Create a new item.
    
    Args:
        request: HTTP request object
        
    Returns:
        HttpResponse: Rendered form page or redirect
    """
    try:
        if request.method == 'POST':
            form = NewItemForm(request.POST, request.FILES)
            
            if form.is_valid():
                item = form.save(commit=False)
                item.created_by = request.user
                item.save()
                
                messages.success(request, f"Item '{item.name}' created successfully!")
                logger.info(f"User {request.user.username} created item {item.name}")
                
                return redirect('item:detail', pk=item.id)
            else:
                messages.error(request, "Please correct the errors below.")
        else:
            form = NewItemForm()
        
        context = {
            'form': form,
            'title': 'Create New Item',
        }
        
        return render(request, 'item/form.html', context)
        
    except Exception as e:
        logger.error(f"Error in new item view for user {request.user.username}: {str(e)}")
        messages.error(request, "An error occurred while creating the item.")
        return redirect('dashboard:index')


@login_required
@require_http_methods(["GET", "POST"])
def edit(request: HttpRequest, pk: int) -> HttpResponse:
    """
    Edit an existing item (only by owner).
    
    Args:
        request: HTTP request object
        pk: Item primary key
        
    Returns:
        HttpResponse: Rendered form page or redirect
    """
    try:
        item = get_object_or_404(Item, pk=pk, created_by=request.user)
        
        if request.method == 'POST':
            form = EditItemForm(request.POST, request.FILES, instance=item)
            
            if form.is_valid():
                updated_item = form.save()
                messages.success(request, f"Item '{updated_item.name}' updated successfully!")
                logger.info(f"User {request.user.username} updated item {updated_item.name}")
                
                return redirect('item:detail', pk=updated_item.id)
            else:
                messages.error(request, "Please correct the errors below.")
        else:
            form = EditItemForm(instance=item)
        
        context = {
            'form': form,
            'title': f'Edit {item.name}',
            'item': item,
        }
        
        return render(request, 'item/form.html', context)
        
    except Http404:
        messages.error(request, "Item not found or you don't have permission to edit it.")
        return redirect('dashboard:index')
    except Exception as e:
        logger.error(f"Error in edit item view for item {pk}: {str(e)}")
        messages.error(request, "An error occurred while editing the item.")
        return redirect('dashboard:index')


@login_required
@require_http_methods(["POST"])
def delete(request: HttpRequest, pk: int) -> HttpResponse:
    """
    Delete an item (only by owner).
    
    Args:
        request: HTTP request object
        pk: Item primary key
        
    Returns:
        HttpResponse: Redirect to dashboard
    """
    try:
        item = get_object_or_404(Item, pk=pk, created_by=request.user)
        item_name = item.name
        item.delete()
        
        messages.success(request, f"Item '{item_name}' deleted successfully!")
        logger.info(f"User {request.user.username} deleted item {item_name}")
        
    except Http404:
        messages.error(request, "Item not found or you don't have permission to delete it.")
    except Exception as e:
        logger.error(f"Error deleting item {pk}: {str(e)}")
        messages.error(request, "An error occurred while deleting the item.")
    
    return redirect('dashboard:index')
