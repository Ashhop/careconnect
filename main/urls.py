# main/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_selection_view, name='home'),  # New home selection page
    path('public/', views.public_summary_view, name='public_summary'),
    path('admin-login/', views.admin_login_view, name='admin_login'),  # Redirect to admin login
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
]
