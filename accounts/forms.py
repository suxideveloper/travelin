from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class UserRegistrationForm(UserCreationForm):
    """Registration form for regular users."""

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'phone', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-input'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.USER
        if commit:
            user.save()
        return user


class AgencyRegistrationForm(UserCreationForm):
    """Registration form for agencies — also creates AgencyProfile."""

    email = forms.EmailField(required=True)
    agency_name = forms.CharField(max_length=200)
    agency_phone = forms.CharField(max_length=20, required=False)
    agency_address = forms.CharField(max_length=300, required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-input'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.AGENCY
        if commit:
            user.save()
            from agency.models import AgencyProfile
            AgencyProfile.objects.create(
                user=user,
                name=self.cleaned_data['agency_name'],
                phone=self.cleaned_data.get('agency_phone', ''),
                email=user.email,
                address=self.cleaned_data.get('agency_address', ''),
            )
        return user


class LoginForm(forms.Form):
    """Simple login form."""

    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-input'
