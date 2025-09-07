from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.text import slugify
from django.urls import reverse
import uuid
import os


def item_image_path(instance, filename):
    """Generate file path for item images."""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('item_images', str(instance.created_by.id), filename)


class Category(models.Model):
    """Product category model with improved validation."""
    name = models.CharField(
        max_length=100, 
        unique=True,
        help_text="Category name (max 100 characters)"
    )
    slug = models.SlugField(
        max_length=100, 
        unique=True, 
        blank=True,
        help_text="URL-friendly version of the name"
    )
    description = models.TextField(
        blank=True, 
        null=True,
        help_text="Optional category description"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('name',)
        verbose_name_plural = 'Categories'
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['slug']),
        ]
    
    def __str__(self) -> str:
        return self.name
    
    def save(self, *args, **kwargs):
        """Auto-generate slug from name if not provided."""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        """Get the URL for this category."""
        return reverse('item:browse') + f'?category={self.id}'


class Item(models.Model):
    """Product item model with enhanced validation and features."""
    category = models.ForeignKey(
        Category, 
        related_name='items', 
        on_delete=models.CASCADE,
        help_text="Product category"
    )
    name = models.CharField(
        max_length=200,
        help_text="Product name (max 200 characters)"
    )
    slug = models.SlugField(
        max_length=200, 
        blank=True,
        help_text="URL-friendly version of the name"
    )
    description = models.TextField(
        blank=True, 
        null=True,
        help_text="Detailed product description"
    )
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text="Price in USD (minimum $0.01)"
    )
    image = models.ImageField(
        upload_to=item_image_path, 
        blank=True, 
        null=True,
        help_text="Product image"
    )
    is_sold = models.BooleanField(
        default=False,
        help_text="Mark as sold"
    )
    is_featured = models.BooleanField(
        default=False,
        help_text="Feature this item on homepage"
    )
    condition = models.CharField(
        max_length=20,
        choices=[
            ('new', 'New'),
            ('like_new', 'Like New'),
            ('good', 'Good'),
            ('fair', 'Fair'),
            ('poor', 'Poor'),
        ],
        default='good',
        help_text="Item condition"
    )
    created_by = models.ForeignKey(
        User, 
        related_name='items', 
        on_delete=models.CASCADE,
        help_text="Item owner"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    views_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of times this item was viewed"
    )
    
    class Meta:
        ordering = ('-created_at',)
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['price']),
            models.Index(fields=['is_sold']),
            models.Index(fields=['category', 'is_sold']),
            models.Index(fields=['created_by']),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(price__gte=0),
                name='price_non_negative'
            ),
            models.UniqueConstraint(
                fields=['name', 'created_by'],
                name='unique_item_per_user'
            )
        ]
    
    def __str__(self) -> str:
        return f"{self.name} - ${self.price}"
    
    def save(self, *args, **kwargs):
        """Auto-generate slug from name if not provided."""
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Item.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        """Get the URL for this item."""
        return reverse('item:detail', kwargs={'pk': self.pk})
    
    def increment_views(self):
        """Increment the view count for this item."""
        self.views_count += 1
        self.save(update_fields=['views_count'])
    
    @property
    def is_available(self) -> bool:
        """Check if item is available for purchase."""
        return not self.is_sold
    
    @property
    def condition_display(self) -> str:
        """Get human-readable condition."""
        return dict(self._meta.get_field('condition').choices)[self.condition]

