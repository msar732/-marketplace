from typing import Dict, Any
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.cache import cache_page
from django.core.exceptions import ValidationError
import logging

from .models import *
from Item.models import Category, Item
from .forms import UserEditForm

logger = logging.getLogger(__name__)


@cache_page(60 * 2)  # Cache for 2 minutes
def index(request: HttpRequest) -> HttpResponse:
    """
    Homepage view displaying featured items and categories.
    
    Args:
        request: HTTP request object
        
    Returns:
        HttpResponse: Rendered homepage
    """
    try:
        # Get featured items first, then regular items
        featured_items = Item.objects.select_related('category', 'created_by').filter(
            is_sold=False, is_featured=True
        )[:6]
        
        # If not enough featured items, fill with regular items
        items_needed = 12 - len(featured_items)
        if items_needed > 0:
            regular_items = Item.objects.select_related('category', 'created_by').filter(
                is_sold=False, is_featured=False
            )[:items_needed]
            items = list(featured_items) + list(regular_items)
        else:
            items = featured_items[:12]
        
        categories = Category.objects.prefetch_related('items').all()[:8]  # Limit categories
        
        context = {
            'categories': categories,
            'products': items,
            'featured_items': featured_items,
        }
        
        return render(request, 'core/index.html', context)
        
    except Exception as e:
        logger.error(f"Error in index view: {str(e)}")
        # Fallback to basic data
        return render(request, 'core/index.html', {
            'categories': Category.objects.all()[:8],
            'products': Item.objects.filter(is_sold=False)[:12],
        })


@require_http_methods(["GET", "POST"])
def loginPage(request: HttpRequest) -> HttpResponse:
    """
    User login view with improved error handling.
    
    Args:
        request: HTTP request object
        
    Returns:
        HttpResponse: Rendered login page or redirect
    """
    if request.user.is_authenticated:
        return redirect('core:index')
    
    if request.method == 'POST':
        try:
            username = request.POST.get('username', '').strip()
            password = request.POST.get('password', '')
            
            if not username or not password:
                messages.error(request, 'Please provide both username and password.')
                return render(request, 'authentication/login.html')
            
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                if user.is_active:
                    login(request, user)
                    messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                    logger.info(f"User {username} logged in successfully")
                    
                    # Redirect to next page if provided
                    next_url = request.GET.get('next', 'core:index')
                    return redirect(next_url)
                else:
                    messages.error(request, 'Your account is disabled.')
            else:
                messages.error(request, 'Invalid username or password.')
                logger.warning(f"Failed login attempt for username: {username}")
                
        except Exception as e:
            logger.error(f"Error in login view: {str(e)}")
            messages.error(request, 'An error occurred during login. Please try again.')
    
    return render(request, 'authentication/login.html')


@require_http_methods(["GET", "POST"])
def registerPage(request: HttpRequest) -> HttpResponse:
    """
    User registration view with enhanced validation.
    
    Args:
        request: HTTP request object
        
    Returns:
        HttpResponse: Rendered registration page or redirect
    """
    if request.user.is_authenticated:
        return redirect('core:index')
    
    form = UserCreationForm()
    
    if request.method == 'POST':
        try:
            form = UserCreationForm(request.POST)
            
            if form.is_valid():
                # Additional validation
                email = request.POST.get('email', '').strip()
                first_name = request.POST.get('first_name', '').strip()
                last_name = request.POST.get('last_name', '').strip()
                
                if not email:
                    messages.error(request, 'Email is required.')
                    return render(request, 'authentication/register.html', {'form': form})
                
                # Check if email already exists
                if User.objects.filter(email=email).exists():
                    messages.error(request, 'An account with this email already exists.')
                    return render(request, 'authentication/register.html', {'form': form})
                
                # Create user
                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    password=form.cleaned_data['password1'],
                    email=email,
                    first_name=first_name,
                    last_name=last_name
                )
                
                login(request, user)
                messages.success(request, f'Welcome to the marketplace, {first_name or user.username}!')
                logger.info(f"New user registered: {user.username}")
                
                return redirect('core:index')
            else:
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f"{field.title()}: {error}")
                        
        except Exception as e:
            logger.error(f"Error in registration view: {str(e)}")
            messages.error(request, 'An error occurred during registration. Please try again.')
    
    return render(request, 'authentication/register.html', {'form': form})


@require_http_methods(["POST"])
def logout_view(request: HttpRequest) -> HttpResponse:
    """
    User logout view.
    
    Args:
        request: HTTP request object
        
    Returns:
        HttpResponse: Redirect to homepage
    """
    try:
        username = request.user.username if request.user.is_authenticated else "Anonymous"
        logout(request)
        messages.success(request, 'You have been logged out successfully.')
        logger.info(f"User {username} logged out")
    except Exception as e:
        logger.error(f"Error in logout view: {str(e)}")
    
    return redirect('core:index')


@login_required
@require_http_methods(["GET", "POST"])
def edit_profile(request: HttpRequest) -> HttpResponse:
    """
    Edit user profile view.
    
    Args:
        request: HTTP request object
        
    Returns:
        HttpResponse: Rendered profile edit page or redirect
    """
    try:
        if request.method == 'POST':
            form = UserEditForm(request.POST, instance=request.user)
            
            if form.is_valid():
                # Check if username is being changed and if it's available
                new_username = form.cleaned_data['username']
                if new_username != request.user.username:
                    if User.objects.filter(username=new_username).exists():
                        messages.error(request, 'This username is already taken.')
                        return render(request, 'core/edit-profile.html', {'form': form})
                
                form.save()
                messages.success(request, 'Your profile has been updated successfully!')
                logger.info(f"User {request.user.username} updated their profile")
                
                return redirect('core:edit_profile')
            else:
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f"{field.replace('_', ' ').title()}: {error}")
        else:
            form = UserEditForm(instance=request.user)
        
        return render(request, 'core/edit-profile.html', {'form': form})
        
    except Exception as e:
        logger.error(f"Error in edit profile view for user {request.user.username}: {str(e)}")
        messages.error(request, 'An error occurred while updating your profile.')
        return redirect('core:index')