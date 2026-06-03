from django import forms
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from decimal import Decimal
from .models import Bicycle, Rental, RentalHistory, BicycleCategory
from .forms import RentalForm, UserRegistrationForm
from datetime import timedelta

def home(request):
    featured_bicycles = Bicycle.objects.filter(status='available')[:6]
    categories = BicycleCategory.objects.all()
    return render(request, 'home.html', {
        'featured_bicycles': featured_bicycles,
        'categories': categories
    })

def bicycle_list(request):
    bicycles = Bicycle.objects.all()
    category_id = request.GET.get('category')
    
    if category_id:
        bicycles = bicycles.filter(category_id=category_id)
    
    categories = BicycleCategory.objects.all()
    
    return render(request, 'bicycle_list.html', {
        'bicycles': bicycles,
        'categories': categories
    })

def bicycle_detail(request, pk):
    bicycle = get_object_or_404(Bicycle, pk=pk)
    return render(request, 'bicycle_detail.html', {'bicycle': bicycle})

@login_required
def rent_bicycle(request, pk):
    bicycle = get_object_or_404(Bicycle, pk=pk)
    
    if bicycle.status != 'available':
        messages.error(request, "This bicycle is not available for rent")
        return redirect('bicycle_detail', pk=pk)
    
    if request.method == 'POST':
        form = RentalForm(request.POST)
        if form.is_valid():
            rental = form.save(commit=False)
            rental.user = request.user
            rental.bicycle = bicycle
            
            # Calculate total price
            duration = rental.end_time - rental.start_time
            if rental.rental_type == 'hourly':
                hours = duration.total_seconds() / 3600
                rental.total_price = bicycle.price_per_hour * Decimal(str(hours))
            else:
                days = duration.days + (duration.seconds / 86400)
                rental.total_price = bicycle.price_per_day * Decimal(str(days))
            
            rental.save()
            
            # Update bicycle status
            bicycle.status = 'rented'
            bicycle.save()
            
            messages.success(request, "Bicycle rented successfully!")
            return redirect('rental_success', rental_id=rental.id)
    else:
        form = RentalForm(initial={'bicycle': bicycle})
        form.fields['bicycle'].initial = bicycle.id
        form.fields['bicycle'].widget = forms.HiddenInput()
    
    return render(request, 'rental_form.html', {
        'form': form,
        'bicycle': bicycle
    })

@login_required
def rental_success(request, rental_id):
    rental = get_object_or_404(Rental, id=rental_id, user=request.user)
    return render(request, 'rental_success.html', {'rental': rental})

@login_required
def my_rentals(request):
    # User as RENTER - bicycles they are renting
    active_rentals = Rental.objects.filter(user=request.user, status='active')
    pending_rentals = Rental.objects.filter(user=request.user, status='pending')
    
    # User as OWNER - their bicycles being rented by others
    active_renters = Rental.objects.filter(
        bicycle__owner=request.user,  # Bicycle belongs to current user
        status='active'
    ).select_related('bicycle', 'user')
    
    return render(request, 'my_rentals.html', {
        'active_rentals': active_rentals,
        'pending_rentals': pending_rentals,
        'active_renters': active_renters,
    })

@login_required
def rental_history(request):
    completed_rentals = Rental.objects.filter(user=request.user, status='completed')
    cancelled_rentals = Rental.objects.filter(user=request.user, status='cancelled')
    
    return render(request, 'rental_history.html', {
        'completed_rentals': completed_rentals,
        'cancelled_rentals': cancelled_rentals
    })

@login_required
def cancel_rental(request, pk):
    rental = get_object_or_404(Rental, pk=pk, user=request.user)
    
    if rental.status == 'pending':
        rental.status = 'cancelled'
        rental.save()
        
        # Make bicycle available again
        bicycle = rental.bicycle
        bicycle.status = 'available'
        bicycle.save()
        
        messages.success(request, "Rental cancelled successfully")
    else:
        messages.error(request, "Cannot cancel this rental")
    
    return redirect('my_rentals')

@login_required
def return_bicycle(request, pk):
    rental = get_object_or_404(Rental, pk=pk, user=request.user)
    
    if rental.status == 'active':
        rental.status = 'completed'
        rental.save()
        
        # Create rental history
        RentalHistory.objects.create(
            rental=rental,
            actual_end_time=timezone.now(),
            total_amount_paid=rental.total_price,
            payment_method='Cash',
            notes='Bicycle returned'
        )
        
        # Make bicycle available again
        bicycle = rental.bicycle
        bicycle.status = 'available'
        bicycle.save()
        
        messages.success(request, "Bicycle returned successfully")
    else:
        messages.error(request, "Cannot return this bicycle")
    
    return redirect('rental_history')

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            from django.contrib.auth.models import User
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password']
            )
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect('home')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, "Login successful!")
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password")
    
    return render(request, 'login.html')

def user_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully")
    return redirect('home')