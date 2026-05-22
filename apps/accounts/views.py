from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views import View
from django.utils.decorators import method_decorator
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordResetForm

from .forms import StudentRegistrationForm, CustomLoginForm, ProfileUpdateForm
from .models import StudentProfile


class RegisterView(View):
    """Student registration view."""
    template_name = 'accounts/register.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard:index')
        form = StudentRegistrationForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Signal already created the profile via get_or_create; update it with actual data
            profile, _ = StudentProfile.objects.get_or_create(user=user)
            profile.mobile = form.cleaned_data['mobile']
            profile.college_name = form.cleaned_data['college_name']
            profile.department = form.cleaned_data['department']
            profile.year = form.cleaned_data['year']
            profile.save()
            login(request, user)
            messages.success(request, f'Welcome to CGCEventHub, {user.first_name}! Your account has been created.')
            return redirect('dashboard:index')
        return render(request, self.template_name, {'form': form})


class LoginView(View):
    """Student login view."""
    template_name = 'accounts/login.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard:index')
        form = CustomLoginForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            next_url = request.GET.get('next', 'dashboard:index')
            return redirect(next_url)
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    """Logout view."""

    def post(self, request):
        logout(request)
        messages.info(request, 'You have been logged out successfully.')
        return redirect('home')

    def get(self, request):
        logout(request)
        return redirect('home')


@method_decorator(login_required, name='dispatch')
class ProfileView(View):
    """View and update user profile."""
    template_name = 'accounts/profile.html'

    def get(self, request):
        profile, _ = StudentProfile.objects.get_or_create(
            user=request.user,
            defaults={'mobile': '', 'college_name': 'CGC', 'department': '', 'year': '1'}
        )
        form = ProfileUpdateForm(instance=profile, user=request.user)
        return render(request, self.template_name, {'form': form, 'profile': profile})

    def post(self, request):
        profile, _ = StudentProfile.objects.get_or_create(
            user=request.user,
            defaults={'mobile': '', 'college_name': 'CGC', 'department': '', 'year': '1'}
        )
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            # Update User fields
            request.user.first_name = form.cleaned_data['first_name']
            request.user.last_name = form.cleaned_data['last_name']
            request.user.email = form.cleaned_data['email']
            request.user.save()
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
        return render(request, self.template_name, {'form': form, 'profile': profile})
