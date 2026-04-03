from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator

# Create your models here.

class CustomUser(AbstractUser):
    """Custom user model with email as username and phone."""
    
    # User type choices
    USER_TYPE_CHOICES = [
        ('CUSTOMER', 'Customer'),
        ('CHANNEL_PARTNER', 'Channel Partner/Agent'),
        ('BUSINESS_PARTNER', 'Business Partner'),
    ]
    
    # Business partner role choices
    BUSINESS_ROLE_CHOICES = [
        ('CEO', 'Chief Executive Officer'),
        ('COO', 'Chief Operating Officer'),
        ('CFO', 'Chief Financial Officer'),
        ('CTO', 'Chief Technology Officer'),
        ('CMO', 'Chief Marketing Officer'),
        ('SALES_HEAD', 'Sales Head'),
        ('OPERATIONS_HEAD', 'Operations Head'),
        ('HR_HEAD', 'HR Head'),
        ('MANAGER', 'Manager'),
        ('EXECUTIVE', 'Executive'),
        ('ADMIN', 'Administrator'),
    ]
    
    email = models.EmailField(unique=True)
    phone = models.CharField(
        max_length=15,
        blank=True,
        validators=[RegexValidator(r'^\d{10,15}$', 'Phone must be 10-15 digits.')],
    )
    city = models.CharField(max_length=50, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    
    # User type and role fields
    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPE_CHOICES,
        default='CUSTOMER',
        db_index=True,
    )
    business_role = models.CharField(
        max_length=20,
        choices=BUSINESS_ROLE_CHOICES,
        blank=True,
        null=True,
        help_text="Only applicable for Business Partners",
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']  # username still required but email is primary login

    def __str__(self):
        return f"{self.email} ({self.get_user_type_display()})"
    
    def is_customer(self):
        """Check if user is a customer."""
        return self.user_type == 'CUSTOMER'
    
    def is_channel_partner(self):
        """Check if user is a channel partner/agent."""
        return self.user_type == 'CHANNEL_PARTNER'
    
    def is_business_partner(self):
        """Check if user is a business partner."""
        return self.user_type == 'BUSINESS_PARTNER'
    
    def is_executive_level(self):
        """Check if user has C-level or head position."""
        executive_roles = ['CEO', 'COO', 'CFO', 'CTO', 'CMO', 'SALES_HEAD', 'OPERATIONS_HEAD', 'HR_HEAD']
        return self.user_type == 'BUSINESS_PARTNER' and self.business_role in executive_roles
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']


class ChannelPartnerProfile(models.Model):
    """Profile for Channel Partners/Agents."""
    
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('SUSPENDED', 'Suspended'),
    ]
    
    APPROVAL_STATUS_CHOICES = [
        ('PENDING', 'Pending Approval'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='channel_partner_profile',
        limit_choices_to={'user_type': 'CHANNEL_PARTNER'},
    )
    agent_code = models.CharField(max_length=20, unique=True, blank=True)
    company_name = models.CharField(max_length=100, blank=True)
    pan_number = models.CharField(max_length=10, blank=True)
    gst_number = models.CharField(max_length=15, blank=True)
    bank_account_number = models.CharField(max_length=20, blank=True)
    bank_ifsc_code = models.CharField(max_length=11, blank=True)
    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text="Commission percentage",
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ACTIVE')
    
    # Approval workflow fields
    approval_status = models.CharField(
        max_length=10,
        choices=APPROVAL_STATUS_CHOICES,
        default='PENDING',
        help_text="Approval status for new channel partner registration",
    )
    approved_by = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_channel_partners',
        limit_choices_to={'user_type': 'BUSINESS_PARTNER'},
        help_text="Business partner who approved this registration",
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True, help_text="Reason for rejection (if applicable)")
    
    assigned_territories = models.JSONField(default=list, blank=True, help_text="List of assigned cities/regions")
    total_leads_generated = models.IntegerField(default=0)
    total_conversions = models.IntegerField(default=0)
    total_commission_earned = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    joined_date = models.DateField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.email} - {self.agent_code} ({self.get_approval_status_display()})"
    
    def conversion_rate(self):
        """Calculate conversion rate."""
        if self.total_leads_generated > 0:
            return (self.total_conversions / self.total_leads_generated) * 100
        return 0
    
    def is_approved(self):
        """Check if the channel partner is approved."""
        return self.approval_status == 'APPROVED'
    
    def is_pending_approval(self):
        """Check if the channel partner is awaiting approval."""
        return self.approval_status == 'PENDING'
    
    def approve(self, approved_by_user):
        """Approve the channel partner registration."""
        from django.utils import timezone
        self.approval_status = 'APPROVED'
        self.approved_by = approved_by_user
        self.approved_at = timezone.now()
        self.user.is_active = True
        self.save()
        self.user.save()
    
    def reject(self, rejected_by_user, reason=''):
        """Reject the channel partner registration."""
        from django.utils import timezone
        self.approval_status = 'REJECTED'
        self.approved_by = rejected_by_user
        self.approved_at = timezone.now()
        self.rejection_reason = reason
        self.user.is_active = False
        self.save()
        self.user.save()
    
    class Meta:
        verbose_name = 'Channel Partner Profile'
        verbose_name_plural = 'Channel Partner Profiles'


class BusinessPartnerProfile(models.Model):
    """Profile for Business Partners (internal team)."""
    
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='business_partner_profile',
        limit_choices_to={'user_type': 'BUSINESS_PARTNER'},
    )
    employee_id = models.CharField(max_length=20, unique=True, blank=True)
    department = models.CharField(max_length=50, blank=True)
    reporting_to = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reportees',
        limit_choices_to={'user_type': 'BUSINESS_PARTNER'},
    )
    date_of_joining = models.DateField(null=True, blank=True)
    salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    emergency_contact = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    
    # Permissions and access
    can_approve_loans = models.BooleanField(default=False)
    can_manage_partners = models.BooleanField(default=False)
    can_view_reports = models.BooleanField(default=False)
    can_manage_finances = models.BooleanField(default=False)
    
    def __str__(self):
        role = self.user.get_business_role_display() if self.user.business_role else 'No Role'
        return f"{self.user.email} - {role}"
    
    class Meta:
        verbose_name = 'Business Partner Profile'
        verbose_name_plural = 'Business Partner Profiles'


class CustomerProfile(models.Model):
    """Extended profile for Customers."""
    
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='customer_profile',
        limit_choices_to={'user_type': 'CUSTOMER'},
    )
    date_of_birth = models.DateField(null=True, blank=True)
    pan_number = models.CharField(max_length=10, blank=True)
    aadhar_number = models.CharField(max_length=12, blank=True)
    address = models.TextField(blank=True)
    occupation = models.CharField(max_length=100, blank=True)
    annual_income = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    credit_score = models.IntegerField(null=True, blank=True)
    
    # Assigned channel partner (if any)
    assigned_partner = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_customers',
        limit_choices_to={'user_type': 'CHANNEL_PARTNER'},
    )
    
    # Customer preferences
    preferred_contact_method = models.CharField(
        max_length=20,
        choices=[('EMAIL', 'Email'), ('PHONE', 'Phone'), ('WHATSAPP', 'WhatsApp')],
        default='EMAIL',
    )
    
    def __str__(self):
        return f"{self.user.email} - Customer"
    
    class Meta:
        verbose_name = 'Customer Profile'
        verbose_name_plural = 'Customer Profiles'


class ServiceCategory(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Service(models.Model):
    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.CASCADE,
        related_name="services",
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.category.name} - {self.name}"


class Lead(models.Model):
    LEAD_SOURCE_CHOICES = [
        ("Website", "Website"),
        ("WhatsApp", "WhatsApp"),
        ("Call", "Call"),
        ("Walk-in", "Walk-in"),
    ]

    lead_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15)
    city = models.CharField(max_length=50)

    service = models.ForeignKey(
        Service,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    # Channel partner who generated this lead
    channel_partner = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='generated_leads',
        limit_choices_to={'user_type': 'CHANNEL_PARTNER'},
        help_text="Channel partner responsible for generating this lead",
    )

    monthly_income = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )

    remarks = models.TextField(blank=True)
    source = models.CharField(
        max_length=20, choices=LEAD_SOURCE_CHOICES, default="Website"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.lead_id
