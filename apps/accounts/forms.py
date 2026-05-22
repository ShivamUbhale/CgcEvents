from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import StudentProfile


class StudentRegistrationForm(UserCreationForm):
    """Registration form for students with all required fields."""

    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'placeholder': 'Last Name'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'placeholder': 'Email Address'})
    )
    mobile = forms.CharField(
        max_length=15,
        widget=forms.TextInput(attrs={'placeholder': 'Mobile Number'})
    )
    college_name = forms.CharField(
        max_length=200,
        initial='CGC',
        widget=forms.TextInput(attrs={'placeholder': 'College / University Name'})
    )
    department = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'Stream / Department (e.g. CSE, ECE)'})
    )
    year = forms.ChoiceField(choices=StudentProfile.YEAR_CHOICES)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'mobile',
                  'college_name', 'department', 'year', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile')
        if not mobile.isdigit() or len(mobile) < 10:
            raise forms.ValidationError('Enter a valid 10-digit mobile number.')
        return mobile

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user


class CustomLoginForm(AuthenticationForm):
    """Login form using email as username."""

    username = forms.EmailField(
        label='Email Address',
        widget=forms.EmailInput(attrs={'placeholder': 'Email Address', 'autofocus': True})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Password'})
    )


class ProfileUpdateForm(forms.ModelForm):
    """Form for updating student profile."""

    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50)
    email = forms.EmailField()

    class Meta:
        model = StudentProfile
        fields = ['mobile', 'college_name', 'department', 'year',
                  'profile_picture', 'bio']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user:
            self.fields['first_name'].initial = self.user.first_name
            self.fields['last_name'].initial = self.user.last_name
            self.fields['email'].initial = self.user.email
