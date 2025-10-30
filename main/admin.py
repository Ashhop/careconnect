from django.contrib import admin
from .models import Donor, Donation, Expense, PublicUser

# Register models to appear in Django admin dashboard
@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'address')

@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ('donor', 'amount', 'date', 'purpose')

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('amount', 'date', 'description', 'donation_used')
    list_filter = ('date',)

@admin.register(PublicUser)
class PublicUserAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'view_time')
