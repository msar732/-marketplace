from django import forms
from django.core.validators import MinValueValidator
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Fieldset, Submit, HTML
from crispy_forms.bootstrap import FormActions

from .models import Item, Category


class NewItemForm(forms.ModelForm):
    """Form for creating new items with enhanced validation and styling."""
    
    class Meta:
        model = Item
        fields = ('category', 'name', 'description', 'price', 'condition', 'image')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'price': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01'}),
        }
        help_texts = {
            'name': 'Enter a descriptive name for your item',
            'description': 'Provide detailed information about your item',
            'price': 'Set your price in USD (minimum $0.01)',
            'condition': 'Select the condition that best describes your item',
            'image': 'Upload a clear photo of your item (optional)',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Item Details',
                Field('category', css_class='form-select'),
                Field('name', css_class='form-control', placeholder='Enter item name'),
                Field('description', css_class='form-control', placeholder='Describe your item...'),
            ),
            Fieldset(
                'Pricing & Condition',
                Field('price', css_class='form-control'),
                Field('condition', css_class='form-select'),
            ),
            Fieldset(
                'Image',
                Field('image', css_class='form-control'),
            ),
            FormActions(
                Submit('submit', 'Create Item', css_class='btn btn-primary'),
                HTML('<a href="{% url "dashboard:index" %}" class="btn btn-secondary">Cancel</a>')
            )
        )
        
        # Add Bootstrap classes to all fields
        for field in self.fields:
            if field not in ['category', 'condition']:
                self.fields[field].widget.attrs.update({'class': 'form-control'})
    
    def clean_name(self):
        """Validate item name."""
        name = self.cleaned_data.get('name')
        if name:
            name = name.strip()
            if len(name) < 3:
                raise forms.ValidationError("Item name must be at least 3 characters long.")
            if len(name) > 200:
                raise forms.ValidationError("Item name cannot exceed 200 characters.")
        return name
    
    def clean_price(self):
        """Validate price."""
        price = self.cleaned_data.get('price')
        if price is not None:
            if price < 0.01:
                raise forms.ValidationError("Price must be at least $0.01.")
            if price > 999999.99:
                raise forms.ValidationError("Price cannot exceed $999,999.99.")
        return price
    
    def clean_image(self):
        """Validate uploaded image."""
        image = self.cleaned_data.get('image')
        if image:
            # Check file size (5MB limit)
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Image file size cannot exceed 5MB.")
            
            # Check file type
            allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
            if hasattr(image, 'content_type') and image.content_type not in allowed_types:
                raise forms.ValidationError("Please upload a valid image file (JPEG, PNG, GIF, or WebP).")
        
        return image


class EditItemForm(forms.ModelForm):
    """Form for editing existing items with enhanced validation and styling."""
    
    class Meta:
        model = Item
        fields = ('name', 'description', 'price', 'condition', 'image', 'is_sold')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'price': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01'}),
            'is_sold': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        help_texts = {
            'name': 'Update the name of your item',
            'description': 'Update the description of your item',
            'price': 'Update your price in USD (minimum $0.01)',
            'condition': 'Update the condition of your item',
            'image': 'Upload a new photo (leave blank to keep current image)',
            'is_sold': 'Check this box if the item has been sold',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Item Details',
                Field('name', css_class='form-control', placeholder='Enter item name'),
                Field('description', css_class='form-control', placeholder='Describe your item...'),
            ),
            Fieldset(
                'Pricing & Condition',
                Field('price', css_class='form-control'),
                Field('condition', css_class='form-select'),
            ),
            Fieldset(
                'Status & Image',
                Field('is_sold', wrapper_class='form-check'),
                Field('image', css_class='form-control'),
            ),
            FormActions(
                Submit('submit', 'Update Item', css_class='btn btn-primary'),
                HTML('<a href="{{ item.get_absolute_url }}" class="btn btn-secondary">Cancel</a>')
            )
        )
        
        # Add Bootstrap classes to fields
        for field in self.fields:
            if field not in ['condition', 'is_sold']:
                self.fields[field].widget.attrs.update({'class': 'form-control'})
    
    def clean_name(self):
        """Validate item name."""
        name = self.cleaned_data.get('name')
        if name:
            name = name.strip()
            if len(name) < 3:
                raise forms.ValidationError("Item name must be at least 3 characters long.")
            if len(name) > 200:
                raise forms.ValidationError("Item name cannot exceed 200 characters.")
        return name
    
    def clean_price(self):
        """Validate price."""
        price = self.cleaned_data.get('price')
        if price is not None:
            if price < 0.01:
                raise forms.ValidationError("Price must be at least $0.01.")
            if price > 999999.99:
                raise forms.ValidationError("Price cannot exceed $999,999.99.")
        return price
    
    def clean_image(self):
        """Validate uploaded image."""
        image = self.cleaned_data.get('image')
        if image:
            # Check file size (5MB limit)
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Image file size cannot exceed 5MB.")
            
            # Check file type
            allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
            if hasattr(image, 'content_type') and image.content_type not in allowed_types:
                raise forms.ValidationError("Please upload a valid image file (JPEG, PNG, GIF, or WebP).")
        
        return image


class ItemSearchForm(forms.Form):
    """Form for searching items with filters."""
    
    query = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search items...',
        })
    )
    
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="All Categories",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    min_price = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False,
        validators=[MinValueValidator(0.01)],
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Min price',
            'step': '0.01',
            'min': '0.01'
        })
    )
    
    max_price = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False,
        validators=[MinValueValidator(0.01)],
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Max price',
            'step': '0.01',
            'min': '0.01'
        })
    )
    
    condition = forms.MultipleChoiceField(
        choices=Item._meta.get_field('condition').choices,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'})
    )
    
    def clean(self):
        """Validate form data."""
        cleaned_data = super().clean()
        min_price = cleaned_data.get('min_price')
        max_price = cleaned_data.get('max_price')
        
        if min_price and max_price and min_price > max_price:
            raise forms.ValidationError("Minimum price cannot be greater than maximum price.")
        
        return cleaned_data
    