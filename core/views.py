from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import json
import random
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from .models import Lead, Service, CustomUser
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import json
import random
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from .models import Lead, Service, CustomUser, ChannelPartnerProfile, BusinessPartnerProfile
from django.contrib.auth.decorators import login_required
from .forms import LeadForm
from django.http import JsonResponse

# Create your views here.


# Business Partner Dashboard View
@login_required
def business_partner_dashboard(request):
    user = request.user
    if user.user_type != 'BUSINESS_PARTNER':
        return redirect('home')

    # Get business partner profile
    profile = getattr(user, 'business_partner_profile', None)

    from django.db import models
    # Lead stats for this business partner (assuming leads assigned to business partner)
    leads = Lead.objects.filter(service__isnull=False)  # You may want to filter by business partner if model supports
    total_leads = leads.count()
    total_conversions = leads.filter(remarks__icontains='converted').count()
    total_sanctioned = leads.aggregate(total=models.Sum('monthly_income'))['total'] or 0

    # Example: add more stats as needed
    context = {
        'profile': profile,
        'total_leads': total_leads,
        'total_conversions': total_conversions,
        'total_sanctioned': total_sanctioned,
    }
    return render(request, 'core/business_partner_dashboard.html', context)



def login_view(request):
    return render(request, "core/login.html")
def blogs(request):
    return render(request, "core/blogs.html")

@csrf_exempt
@require_POST
def create_lead(request):
    try:
        data = json.loads(request.body)

        required = ["full_name", "mobile", "city"]
        for field in required:
            if not data.get(field):
                return JsonResponse({"error": f"{field} is required"}, status=400)

        service = None
        if data.get("service_id"):
            service = Service.objects.filter(id=data["service_id"], is_active=True).first()

        lead_id = f"SCAPL-{random.randint(100000, 999999)}"

        lead = Lead.objects.create(
            lead_id=lead_id,
            full_name=data["full_name"],
            mobile=data["mobile"],
            city=data["city"],
            monthly_income=data.get("monthly_income"),
            remarks=data.get("remarks", ""),
            service=service,
            source="Website",
        )

        return JsonResponse({
            "message": "Thank you. Our team will contact you shortly.",
            "lead_id": lead.lead_id,
        }, status=201)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

# Business Partner Dashboard View

@login_required
def generate_lead(request):
    if request.method == 'POST':
        form = LeadForm(request.POST)
        if form.is_valid():
            lead = form.save()
            return JsonResponse({
                'lead_id': lead.lead_id,
                'message': 'Lead generated successfully.'
            })
        else:
            return JsonResponse({'error': form.errors.as_json()}, status=400)
    else:
        # For GET, return form for modal rendering
        form = LeadForm()
        return render(request, 'core/generate_lead.html', {'form': form})

@login_required
def admin_dashboard(request):
    form = LeadForm()
    return render(request, 'core/admin_dashboard.html', {'form': form, 'user': request.user})
    total_leads = leads.count()
    total_conversions = leads.filter(remarks__icontains='converted').count()
    total_sanctioned = leads.aggregate(total=models.Sum('monthly_income'))['total'] or 0

    # Example: add more stats as needed
    context = {
        'profile': profile,
        'total_leads': total_leads,
        'total_conversions': total_conversions,
        'total_sanctioned': total_sanctioned,
    }
    return render(request, 'core/business_partner_dashboard.html', context)


# Business Partner Registration View
def register_business_partner(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')
        phone = request.POST.get('phone', '').strip()
        city = request.POST.get('city', '').strip()
        business_role = request.POST.get('business_role', '').strip()

        errors = []
        if not email or '@' not in email:
            errors.append('Valid email required.')
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if password != password2:
            errors.append('Passwords do not match.')
        if not business_role:
            errors.append('Business role is required.')
        if CustomUser.objects.filter(email=email).exists():
            errors.append('Email already registered.')
        if CustomUser.objects.filter(username=username).exists():
            errors.append('Username already taken.')

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'core/register_business_partner.html')

        user = CustomUser.objects.create_user(
            email=email,
            username=username,
            password=password,
            phone=phone,
            city=city,
            user_type='BUSINESS_PARTNER',
            business_role=business_role,
        )
        user.is_active = True  # Business partners are active immediately
        user.save()
        BusinessPartnerProfile.objects.create(user=user)
        messages.success(request, 'Business Partner registered successfully! You can now log in.')
        return redirect('login')

    return render(request, 'core/register_business_partner.html')



# Admin dashboard for superuser/business partner
@login_required
def admin_dashboard(request):
    user = request.user
    if not (user.is_superuser or user.user_type == 'BUSINESS_PARTNER'):
        return redirect('home')
    return render(request, 'core/admin_dashboard.html', {'show_navbar': True})

# List of pending channel partners
@login_required
def pending_channel_partners(request):
    user = request.user
    if not (user.is_superuser or user.user_type == 'BUSINESS_PARTNER'):
        return redirect('home')
    pending = ChannelPartnerProfile.objects.filter(approval_status='PENDING')
    return render(request, 'core/pending_channel_partners.html', {'pending': pending, 'show_navbar': True})

# Detail view for a pending channel partner
@login_required
def channel_partner_detail(request, profile_id):
    user = request.user
    if not (user.is_superuser or user.user_type == 'BUSINESS_PARTNER'):
        return redirect('home')
    profile = ChannelPartnerProfile.objects.get(id=profile_id)
    return render(request, 'core/channel_partner_detail.html', {'profile': profile, 'show_navbar': True})

# Confirm (approve) a channel partner
@login_required
@require_POST
def confirm_channel_partner(request, profile_id):
    user = request.user
    if not (user.is_superuser or user.user_type == 'BUSINESS_PARTNER'):
        return redirect('home')
    profile = ChannelPartnerProfile.objects.get(id=profile_id)
    profile.approve(approved_by_user=user)
    pending = ChannelPartnerProfile.objects.filter(approval_status='PENDING')
    return render(request, 'core/pending_channel_partners.html', {'pending': pending, 'show_navbar': True})

# Admin/staff dashboard for pending partner registrations
@login_required
def admin_pending_partners(request):
    user = request.user
    if not (user.is_superuser or user.user_type == 'BUSINESS_PARTNER'):
        return redirect('home')
    pending_channel_partners = ChannelPartnerProfile.objects.filter(approval_status='PENDING')
    pending_business_partners = BusinessPartnerProfile.objects.filter(user__is_active=False)
    return render(request, 'core/admin_pending_partners.html', {
        'pending_channel_partners': pending_channel_partners,
        'pending_business_partners': pending_business_partners,
        'show_navbar': True,
    })

@login_required
@require_POST
def approve_channel_partner(request, profile_id):
    user = request.user
    if not (user.is_superuser or user.user_type == 'BUSINESS_PARTNER'):
        return redirect('home')
    profile = ChannelPartnerProfile.objects.get(id=profile_id)
    profile.approve(approved_by_user=user)
    # Instead of redirect, render the admin_pending_partners view directly to preserve context
    pending_channel_partners = ChannelPartnerProfile.objects.filter(approval_status='PENDING')
    pending_business_partners = BusinessPartnerProfile.objects.filter(user__is_active=False)
    return render(request, 'core/admin_pending_partners.html', {
        'pending_channel_partners': pending_channel_partners,
        'pending_business_partners': pending_business_partners,
        'show_navbar': True,
    })

@login_required
@require_POST
def approve_business_partner(request, profile_id):
    user = request.user
    if not (user.is_superuser or user.user_type == 'BUSINESS_PARTNER'):
        return redirect('home')
    profile = BusinessPartnerProfile.objects.get(id=profile_id)
    profile.user.is_active = True
    profile.user.save()
    # Instead of redirect, render the admin_pending_partners view directly to preserve context
    pending_channel_partners = ChannelPartnerProfile.objects.filter(approval_status='PENDING')
    pending_business_partners = BusinessPartnerProfile.objects.filter(user__is_active=False)
    return render(request, 'core/admin_pending_partners.html', {
        'pending_channel_partners': pending_channel_partners,
        'pending_business_partners': pending_business_partners,
        'show_navbar': True,
    })

# Dashboard for channel partners
@login_required
def channel_partner_dashboard(request):
    user = request.user
    if user.user_type != 'CHANNEL_PARTNER':
        return redirect('home')

    leads = Lead.objects.filter(channel_partner=user).order_by('-created_at')
    total_leads = leads.count()
    # Assuming conversion = has remarks or some flag, else just count all
    total_conversions = leads.filter(remarks__icontains='converted').count() if 'remarks' in Lead._meta.fields_map else 0
    # If you have a status field, use that instead
    for lead in leads:
        lead.converted = 'converted' in (lead.remarks or '').lower()

    context = {
        'leads': leads,
        'total_leads': total_leads,
        'total_conversions': total_conversions,
    }
    return render(request, 'core/channel_partner_dashboard.html', context)



def home(request):
    user = request.user
    if user.is_authenticated:
        # Redirect to dashboard based on user type
        if user.is_superuser:
            return redirect('admin-dashboard')
        elif user.user_type == 'BUSINESS_PARTNER':
            return redirect('business-partner-dashboard')
        elif user.user_type == 'CHANNEL_PARTNER':
            return redirect('channel-partner-dashboard')
        else:
            # Default: show superuser dashboard for other types
            return redirect('admin-dashboard')
    return render(request, "core/index.html", {"user": user})

def service_page(request, category, sub=None):
    context = {
        "category": category.replace("-", " ").title(),
        "sub": sub.replace("-", " ").title() if sub else None,
    }
    return render(request, "core/service_detail.html", context)


def emi_calculator(request):
    return render(request, "core/emi_calculator.html")


def credit_score(request):
    return render(request, "core/credit_score.html")


def home(request):
    user = request.user
    if user.is_authenticated and user.is_superuser:
        return render(request, "core/superuser_dashboard.html", {"user": user, "show_navbar": True})
    return render(request, "core/index.html", {"user": user})




@require_GET
def list_services(request):
    services = Service.objects.filter(is_active=True).select_related("category")

    data = [
        {
            "id": service.id,
            "name": service.name,
            "category": service.category.name,
        }
        for service in services
    ]

    return JsonResponse(data, safe=False)


def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')
        phone = request.POST.get('phone', '').strip()
        city = request.POST.get('city', '').strip()
        user_type = request.POST.get('user_type', 'CUSTOMER').strip()
        
        # Channel partner specific fields
        company_name = request.POST.get('company_name', '').strip()
        pan_number = request.POST.get('pan_number', '').strip()
        agree_terms = request.POST.get('agree_terms')

        errors = []
        
        if not email or '@' not in email:
            errors.append('Valid email required.')
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if password != password2:
            errors.append('Passwords do not match.')
        
        # Validate user type
        if user_type not in ['CUSTOMER', 'CHANNEL_PARTNER', 'BUSINESS_PARTNER']:
            errors.append('Invalid user type selected.')

        # Additional validation for channel partners
        if user_type == 'CHANNEL_PARTNER':
            if not company_name:
                errors.append('Company name is required for channel partners.')
            if not agree_terms:
                errors.append('You must agree to the terms and conditions to register as a Channel Partner.')

        # Additional validation for business partners
        business_role = request.POST.get('business_role', '').strip()
        if user_type == 'BUSINESS_PARTNER':
            if not business_role:
                errors.append('Business role is required for business partners.')

        if CustomUser.objects.filter(email=email).exists():
            errors.append('Email already registered.')
        if CustomUser.objects.filter(username=username).exists():
            errors.append('Username already taken.')

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'core/register.html', {'user_type': user_type})

        # Create user with appropriate type
        user = CustomUser.objects.create_user(
            email=email,
            username=username,
            password=password,
            phone=phone,
            city=city,
            user_type=user_type,
            business_role=business_role if user_type == 'BUSINESS_PARTNER' else '',
        )

        # Handle different registration flows
        if user_type == 'CHANNEL_PARTNER':
            # Channel partner needs approval - user is set to inactive by signal
            from .models import ChannelPartnerProfile
            # Profile is auto-created by signal, but update additional details
            if hasattr(user, 'channel_partner_profile'):
                profile = user.channel_partner_profile
                profile.company_name = company_name
                profile.pan_number = pan_number
                profile.save()
            # Redirect to approval pending page
            return redirect('registration_pending')
        elif user_type == 'BUSINESS_PARTNER':
            user.is_active = True
            user.save()
            from .models import BusinessPartnerProfile
            BusinessPartnerProfile.objects.create(user=user)
            messages.success(request, 'Business Partner registered successfully! You can now log in.')
            return redirect('login')
        else:
            # Customer can login immediately
            user.is_active = True
            user.save()
            messages.success(request, 'Registration successful! Please log in to access our services.')
            return redirect('login')

    return render(request, 'core/register.html')


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        error = None

        # Check if user exists and if they're a channel partner pending approval
        try:
            user_obj = CustomUser.objects.get(email=email)
            if user_obj.user_type == 'CHANNEL_PARTNER' and not user_obj.is_active:
                if hasattr(user_obj, 'channel_partner_profile'):
                    profile = user_obj.channel_partner_profile
                    if profile.approval_status == 'PENDING':
                        messages.warning(request, 'Your account is pending approval. You will be notified once approved.')
                        return render(request, 'core/login.html')
                    elif profile.approval_status == 'REJECTED':
                        messages.error(request, f'Your registration was not approved. {profile.rejection_reason}')
                        return render(request, 'core/login.html')
        except CustomUser.DoesNotExist:
            error = 'Invalid email or password.'

        # Use email for authentication, as USERNAME_FIELD is 'email'
        user = authenticate(request, email=email, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                messages.success(request, f'Welcome, {user.email}!')
                # Redirect based on user type
                if user.is_superuser:
                    return redirect('admin-dashboard')
                elif user.user_type == 'BUSINESS_PARTNER':
                    return redirect('business-partner-dashboard')
                elif user.user_type == 'CHANNEL_PARTNER':
                    return redirect('channel-partner-dashboard')
                else:
                    return redirect('home')
            else:
                # Only channel partners require approval
                if user.user_type == 'CHANNEL_PARTNER':
                    messages.warning(request, 'Your registration is pending admin approval.')
                else:
                    messages.warning(request, 'Your account is inactive. Please contact support.')
        else:
            error = error or 'Invalid email or password.'
        if error:
            messages.error(request, error)
        return render(request, 'core/login.html')
    return render(request, 'core/login.html')


def registration_pending(request):
    """Page shown to channel partners after registration while pending approval."""
    return render(request, 'core/registration_pending.html')


def user_logout(request):
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('home')


@login_required(login_url='login')
def profile(request):
    user = request.user
    if request.method == 'POST':
        user.phone = request.POST.get('phone', user.phone)
        user.city = request.POST.get('city', user.city)
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)

        if 'profile_picture' in request.FILES:
            user.profile_picture = request.FILES['profile_picture']

        user.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('profile')

    return render(request, 'core/profile.html', {'user': user})

