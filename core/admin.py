from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

# Register your models here.
from .models import (
    ServiceCategory, 
    Service, 
    Lead, 
    CustomUser,
    ChannelPartnerProfile,
    BusinessPartnerProfile,
    CustomerProfile,
)


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Profile', {'fields': ('phone', 'city', 'profile_picture', 'is_verified')}),
        ('User Type & Role', {'fields': ('user_type', 'business_role')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {
            'fields': ('email', 'phone', 'city', 'user_type', 'business_role'),
        }),
    )
    list_display = ("email", "username", "user_type", "business_role", "phone", "city", "is_verified", "is_staff")
    list_filter = ("is_staff", "is_active", "is_verified", "user_type", "business_role", "created_at")
    search_fields = ("email", "username", "phone")
    ordering = ("-created_at",)


@admin.register(ChannelPartnerProfile)
class ChannelPartnerProfileAdmin(admin.ModelAdmin):
    list_display = (
        "agent_code",
        "user",
        "company_name",
        "approval_status",
        "status",
        "commission_rate",
        "total_leads_generated",
        "total_conversions",
        "joined_date",
    )
    list_filter = ("approval_status", "status", "joined_date")
    search_fields = ("agent_code", "user__email", "company_name", "pan_number")
    readonly_fields = ("joined_date", "total_leads_generated", "total_conversions", "total_commission_earned", "approved_at")
    
    fieldsets = (
        ('User Info', {'fields': ('user', 'agent_code', 'company_name')}),
        ('Approval Status', {
            'fields': ('approval_status', 'approved_by', 'approved_at', 'rejection_reason'),
            'description': 'Manage channel partner approval workflow',
        }),
        ('Business Details', {'fields': ('pan_number', 'gst_number', 'commission_rate', 'status')}),
        ('Banking Details', {'fields': ('bank_account_number', 'bank_ifsc_code')}),
        ('Performance', {'fields': ('assigned_territories', 'total_leads_generated', 'total_conversions', 'total_commission_earned')}),
        ('Dates', {'fields': ('joined_date',)}),
    )
    
    actions = ['approve_channel_partners', 'reject_channel_partners']
    
    def approve_channel_partners(self, request, queryset):
        """Bulk approve selected channel partners."""
        approved_count = 0
        for profile in queryset.filter(approval_status='PENDING'):
            profile.approve(request.user)
            approved_count += 1
        self.message_user(request, f"{approved_count} channel partner(s) approved successfully.")
    approve_channel_partners.short_description = "Approve selected channel partners"
    
    def reject_channel_partners(self, request, queryset):
        """Bulk reject selected channel partners."""
        rejected_count = 0
        for profile in queryset.filter(approval_status='PENDING'):
            profile.reject(request.user, reason="Rejected by admin")
            rejected_count += 1
        self.message_user(request, f"{rejected_count} channel partner(s) rejected.")
    reject_channel_partners.short_description = "Reject selected channel partners"
    
    def get_queryset(self, request):
        """Customize queryset based on user role."""
        qs = super().get_queryset(request)
        # If user is a business partner with limited access, filter accordingly
        if hasattr(request.user, 'business_partner_profile'):
            # Show all pending approvals to executives
            if request.user.is_executive_level():
                return qs
        return qs


@admin.register(BusinessPartnerProfile)
class BusinessPartnerProfileAdmin(admin.ModelAdmin):
    list_display = (
        "employee_id",
        "user",
        "get_role",
        "department",
        "reporting_to",
        "date_of_joining",
    )
    list_filter = ("department", "date_of_joining", "can_approve_loans", "can_manage_partners")
    search_fields = ("employee_id", "user__email", "department")
    
    fieldsets = (
        ('User Info', {'fields': ('user', 'employee_id', 'department')}),
        ('Reporting', {'fields': ('reporting_to', 'date_of_joining')}),
        ('Personal Details', {'fields': ('salary', 'emergency_contact', 'address')}),
        ('Permissions', {'fields': ('can_approve_loans', 'can_manage_partners', 'can_view_reports', 'can_manage_finances')}),
    )
    
    def get_role(self, obj):
        return obj.user.get_business_role_display() if obj.user.business_role else 'No Role'
    get_role.short_description = 'Role'


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "occupation",
        "annual_income",
        "credit_score",
        "assigned_partner",
        "preferred_contact_method",
    )
    list_filter = ("occupation", "preferred_contact_method", "assigned_partner")
    search_fields = ("user__email", "pan_number", "aadhar_number")
    
    fieldsets = (
        ('User Info', {'fields': ('user', 'date_of_birth')}),
        ('Identity', {'fields': ('pan_number', 'aadhar_number', 'address')}),
        ('Financial', {'fields': ('occupation', 'annual_income', 'credit_score')}),
        ('Assignment', {'fields': ('assigned_partner', 'preferred_contact_method')}),
    )


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "is_active")
    list_filter = ("category", "is_active")


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = (
        "lead_id",
        "full_name",
        "mobile",
        "city",
        "service",
        "source",
        "created_at",
    )
    search_fields = ("lead_id", "full_name", "mobile")
    list_filter = ("service", "city", "source")

