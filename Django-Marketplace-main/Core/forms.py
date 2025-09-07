from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.core.validators import RegexValidator
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field, Fieldset, Submit, HTML
from crispy_forms.bootstrap import FormActions


class EnhancedUserCreationForm(UserCreationForm):
    """Enhanced user registration form with additional fields."""
    
    first_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your first name'
        })
    )
    
    last_name = forms.CharField(
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your last name'
        })
    )
    
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address'
        })
    )
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Add Bootstrap classes to password fields
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Choose a username'
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter a strong password'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm your password'
        })
        
        # Update help texts
        self.fields['username'].help_text = 'Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.'
        self.fields['password1'].help_text = 'Your password must contain at least 8 characters and cannot be entirely numeric.'
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Personal Information',
                Field('first_name'),
                Field('last_name'),
                Field('email'),
            ),
            Fieldset(
                'Account Details',
                Field('username'),
                Field('password1'),
                Field('password2'),
            ),
            FormActions(
                Submit('submit', 'Create Account', css_class='btn btn-primary'),
                HTML('<a href="{% url "core:login" %}" class="btn btn-secondary">Already have an account?</a>')
            )
        )
    
    def clean_email(self):
        """Validate email uniqueness."""
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email
    
    def clean_first_name(self):
        """Validate first name."""
        first_name = self.cleaned_data.get('first_name')
        if first_name:
            first_name = first_name.strip().title()
            if len(first_name) < 2:
                raise forms.ValidationError("First name must be at least 2 characters long.")
        return first_name
    
    def clean_last_name(self):
        """Validate last name."""
        last_name = self.cleaned_data.get('last_name')
        if last_name:
            last_name = last_name.strip().title()
            if len(last_name) < 2:
                raise forms.ValidationError("Last name must be at least 2 characters long.")
        return last_name


class UserEditForm(forms.ModelForm):
    """Enhanced user profile edit form."""
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your first name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your last name'
            }),
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your username'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'readonly': 'readonly',
                'title': 'Email cannot be changed'
            }),
        }
        help_texts = {
            'first_name': 'Your first name',
            'last_name': 'Your last name',
            'username': 'Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.',
            'email': 'Email address cannot be changed',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Fieldset(
                'Personal Information',
                Field('first_name'),
                Field('last_name'),
            ),
            Fieldset(
                'Account Information',
                Field('username'),
                Field('email'),
            ),
            FormActions(
                Submit('submit', 'Update Profile', css_class='btn btn-primary'),
                HTML('<a href="{% url "core:index" %}" class="btn btn-secondary">Cancel</a>')
            )
        )
    
    def clean_first_name(self):
        """Validate first name."""
        first_name = self.cleaned_data.get('first_name')
        if first_name:
            first_name = first_name.strip().title()
            if len(first_name) < 2:
                raise forms.ValidationError("First name must be at least 2 characters long.")
        return first_name
    
    def clean_last_name(self):
        """Validate last name."""
        last_name = self.cleaned_data.get('last_name')
        if last_name:
            last_name = last_name.strip().title()
            if len(last_name) < 2:
                raise forms.ValidationError("Last name must be at least 2 characters long.")
        return last_name
    
    def clean_username(self):
        """Validate username uniqueness (excluding current user)."""
        username = self.cleaned_data.get('username')
        if username:
            username = username.strip()
            if self.instance and username != self.instance.username:
                if User.objects.filter(username=username).exists():
                    raise forms.ValidationError("This username is already taken.")
        return username


class ContactForm(forms.Form):
    """Contact form for general inquiries."""
    
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your full name'
        })
    )
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your email address'
        })
    )
    
    subject = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Subject of your message'
        })
    )
    
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Your message...'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Field('name'),
            Field('email'),
            Field('subject'),
            Field('message'),
            FormActions(
                Submit('submit', 'Send Message', css_class='btn btn-primary'),
            )
        )
    
    def clean_message(self):
        """Validate message content."""
        message = self.cleaned_data.get('message')
        if message:
            message = message.strip()
            if len(message) < 10:
                raise forms.ValidationError("Message must be at least 10 characters long.")
        return message
