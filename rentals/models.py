from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class BicycleCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=50, help_text="FontAwesome icon class", blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Bicycle Categories"

class Bicycle(models.Model):
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('rented', 'Rented'),
        ('maintenance', 'Under Maintenance'),
    ]

    name = models.CharField(max_length=200)
    category = models.ForeignKey(BicycleCategory, on_delete=models.CASCADE, related_name='bicycles')
    description = models.TextField()
    price_per_hour = models.DecimalField(max_digits=6, decimal_places=2)
    price_per_day = models.DecimalField(max_digits=6, decimal_places=2)
    image = models.ImageField(upload_to='bicycles/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    #  owner field
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_bicycles', null=True, blank=True)

    def __str__(self):
        return self.name

class Rental(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    RENTAL_TYPE_CHOICES = [
        ('hourly', 'Hourly'),
        ('daily', 'Daily'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rentals')
    bicycle = models.ForeignKey(Bicycle, on_delete=models.CASCADE, related_name='rentals')
    rental_type = models.CharField(max_length=10, choices=RENTAL_TYPE_CHOICES)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    total_price = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.bicycle.name}"

    class Meta:
        ordering = ['-created_at']

class RentalHistory(models.Model):
    rental = models.OneToOneField(Rental, on_delete=models.CASCADE, related_name='history')
    actual_end_time = models.DateTimeField(null=True, blank=True)
    total_amount_paid = models.DecimalField(max_digits=8, decimal_places=2)
    payment_method = models.CharField(max_length=50)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"History: {self.rental}"