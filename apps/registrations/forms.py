from django import forms
from .models import EventRegistration


class EventRegistrationForm(forms.ModelForm):
    class Meta:
        model = EventRegistration
        fields = ['full_name', 'email', 'mobile', 'college', 'department', 'year', 'additional_info']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Your Full Name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email Address'}),
            'mobile': forms.TextInput(attrs={'placeholder': '10-digit Mobile Number'}),
            'college': forms.TextInput(attrs={'placeholder': 'College / University Name'}),
            'department': forms.TextInput(attrs={'placeholder': 'Department / Stream'}),
            'additional_info': forms.Textarea(attrs={
                'placeholder': 'Any additional information or questions (optional)',
                'rows': 3
            }),
        }

    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile')
        if not mobile.isdigit() or len(mobile) < 10:
            raise forms.ValidationError('Enter a valid 10-digit mobile number.')
        return mobile
