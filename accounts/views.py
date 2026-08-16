from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect

from .forms import ClientSignUpForm, ProfileUpdateForm
from .models import User


def client_signup(request):
    if request.method == 'POST':
        form = ClientSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('accounts:dashboard')
    else:
        form = ClientSignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def dashboard(request):
    user = request.user
    if user.role == User.Role.THERAPIST:
        return redirect('appointments:therapist_dashboard')
    if user.role == User.Role.ADMIN or user.is_superuser:
        return redirect('appointments:admin_dashboard')
    return redirect('appointments:client_dashboard')


@login_required
def profile_update(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('accounts:dashboard')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})
