from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('bicycles/', views.bicycle_list, name='bicycle_list'),
    path('bicycle/<int:pk>/', views.bicycle_detail, name='bicycle_detail'),
    path('rent/<int:pk>/', views.rent_bicycle, name='rent_bicycle'),
    path('rental-success/<int:rental_id>/', views.rental_success, name='rental_success'),
    path('my-rentals/', views.my_rentals, name='my_rentals'),
    path('rental-history/', views.rental_history, name='rental_history'),
    path('cancel-rental/<int:pk>/', views.cancel_rental, name='cancel_rental'),
    path('return-bicycle/<int:pk>/', views.return_bicycle, name='return_bicycle'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
]