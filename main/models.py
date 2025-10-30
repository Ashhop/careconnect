from django.db import models
from django.contrib.auth.models import User

class Donor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    address = models.CharField(max_length=255)

    def __str__(self):
        return self.user.username

class Donation(models.Model):
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='donations')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    purpose = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.donor.user.username} - ₹{self.amount} on {self.date}"

class Expense(models.Model):
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    description = models.CharField(max_length=255)
    donation_used = models.ForeignKey(Donation, on_delete=models.SET_NULL, null=True, related_name='expenses')

    def __str__(self):
        return f"₹{self.amount} - {self.description}"

class PublicUser(models.Model):
    ip_address = models.CharField(max_length=20)
    view_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.ip_address} at {self.view_time}"
