from django.contrib import admin
from .models import BicycleCategory, Bicycle, Rental, RentalHistory

@admin.register(BicycleCategory)
class BicycleCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon']
    search_fields = ['name']

@admin.register(Bicycle)
class BicycleAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price_per_hour', 'price_per_day', 'status']
    list_filter = ['status', 'category']
    search_fields = ['name', 'description']

@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display = ['user', 'bicycle', 'rental_type', 'start_time', 'end_time', 'total_price', 'status']
    list_filter = ['status', 'rental_type']
    search_fields = ['user__username', 'bicycle__name']

@admin.register(RentalHistory)
class RentalHistoryAdmin(admin.ModelAdmin):
    list_display = ['rental', 'total_amount_paid', 'payment_method']