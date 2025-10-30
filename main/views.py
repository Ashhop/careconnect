from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Donor, Donation, Expense
from .forms import RegistrationForm, LoginForm
from django.db.models import Sum

def home_selection_view(request):
    # Role selection page
    return render(request, 'main/home.html')

def admin_login_view(request):
    # Redirect to built-in Django admin login page
    return redirect('/admin/')

def public_summary_view(request):
    donations = Donation.objects.all()
    expenses = Expense.objects.all()
    total_donations = donations.aggregate(Sum('amount'))['amount__sum'] or 0
    total_expenses = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    donation_chart_data = [{'label': d.donor.user.username, 'amount': float(d.amount)} for d in donations]
    expense_chart_data = [{'label': e.description, 'amount': float(e.amount)} for e in expenses]
    return render(request, 'main/public_summary.html', {
        'donations': donations,
        'expenses': expenses,
        'total_donations': total_donations,
        'total_expenses': total_expenses,
        'donation_chart_data': donation_chart_data,
        'expense_chart_data': expense_chart_data,
    })

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            Donor.objects.create(
                user=user,
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address'],
            )
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegistrationForm()
    return render(request, 'main/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user is not None and hasattr(user, 'donor'):
                login(request, user)
                return redirect('dashboard')
            else:
                form.add_error(None, "Invalid credentials or you are not registered as a donor.")
    else:
        form = LoginForm()
    return render(request, 'main/login.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

def is_admin(user):
    return user.is_superuser

def is_donor(user):
    return hasattr(user, 'donor')

@login_required
def dashboard_view(request):
    if is_admin(request.user):
        return admin_dashboard(request)
    elif is_donor(request.user):
        return donor_dashboard(request)
    else:
        return redirect('public_summary')

@login_required
def admin_dashboard(request):
    donors = Donor.objects.all()
    donations = Donation.objects.select_related('donor').all()
    expenses = Expense.objects.select_related('donation_used').all()

    if request.method == "POST":
        if 'add_donor' in request.POST:
            username = request.POST.get('username')
            password = request.POST.get('password')
            email = request.POST.get('email')
            phone = request.POST.get('phone')
            address = request.POST.get('address')
            user = User.objects.create_user(username=username, password=password, email=email)
            Donor.objects.create(user=user, phone=phone, address=address)
        elif 'add_donation' in request.POST:
            donor_id = request.POST.get('donor')
            amount = request.POST.get('amount')
            purpose = request.POST.get('purpose')
            donor = Donor.objects.get(id=donor_id)
            Donation.objects.create(donor=donor, amount=amount, purpose=purpose)
        elif 'add_expense' in request.POST:
            amount = request.POST.get('amount')
            description = request.POST.get('description')
            donation_id = request.POST.get('donation_used')
            donation = Donation.objects.get(id=donation_id) if donation_id else None
            Expense.objects.create(amount=amount, description=description, donation_used=donation)

    return render(request, 'main/admin_dashboard.html', {
        'donors': donors,
        'donations': donations,
        'expenses': expenses,
    })

@login_required
def donor_dashboard(request):
    try:
        donor = Donor.objects.get(user=request.user)
    except Donor.DoesNotExist:
        return redirect('home')

    donations = donor.donations.all().order_by('-date')
    donation_usage = []
    for donation in donations:
        expenses = donation.expenses.all()
        donation_usage.append({
            'donation': donation,
            'expenses': expenses,
            'total_expenses': sum(e.amount for e in expenses),
        })

    total_donated = donations.aggregate(total=Sum('amount'))['total'] or 0

    return render(request, 'main/donor_dashboard.html', {
        'donor': donor,
        'donations': donations,
        'donation_usage': donation_usage,
        'total_donated': total_donated,
    })
