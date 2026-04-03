
from django.urls import path
from .views import (
    home,
    create_lead,
    generate_lead,
    list_services,
    service_page,
    emi_calculator,
    credit_score,
    blogs,
    login_view,
    register,
    user_login,
    user_logout,
    profile,
    registration_pending,
    channel_partner_dashboard,
    admin_dashboard,
    pending_channel_partners,
    channel_partner_detail,
    confirm_channel_partner,
    admin_pending_partners,
    approve_channel_partner,
    approve_business_partner,
    register_business_partner,
    business_partner_dashboard,
)




urlpatterns = [
    path("channel-partner/create-lead/", create_lead, name="channel-partner-create-lead"),
    path("admin/channel-partner/create-lead/", generate_lead, name="admin-channel-partner-create-lead"),
    path("generate-lead/", generate_lead, name="generate-lead"),
    path("", home, name="home"),
    path("api/lead/create/", create_lead, name="create-lead"),
    path("api/services/", list_services, name="list-services"),
    path("services/<str:category>/", service_page, name="service-category"),
    path("services/<str:category>/<str:sub>/", service_page, name="service-sub"),

    path("emi-calculator/", emi_calculator, name="emi-calculator"),
    path("credit-score/", credit_score, name="credit-score"),
    path("blogs/", blogs, name="blogs"),

    # Auth routes
    path("register/", register, name="register"),
    path("register-business-partner/", register_business_partner, name="register-business-partner"),
    path("login/", user_login, name="login"),
    path("logout/", user_logout, name="logout"),
    path("profile/", profile, name="profile"),
    path("registration-pending/", registration_pending, name="registration_pending"),

    # Channel partner dashboard and lead creation
    path("channel-partner/dashboard/", channel_partner_dashboard, name="channel-partner-dashboard"),
    path("business-partner/dashboard/", business_partner_dashboard, name="business-partner-dashboard"),
    ## Removed superuser/dashboard/ route
    # Admin dashboard and pending channel partners
    path("admin/dashboard/", admin_dashboard, name="admin-dashboard"),
    path("admin/pending-channel-partners/", pending_channel_partners, name="pending-channel-partners"),
    path("admin/channel-partner/<int:profile_id>/", channel_partner_detail, name="channel-partner-detail"),
    path("admin/confirm-channel-partner/<int:profile_id>/", confirm_channel_partner, name="confirm-channel-partner"),
    # (legacy) Admin/staff dashboard for pending partners
    path("admin/pending-partners/", admin_pending_partners, name="admin-pending-partners"),
    path("admin/approve-channel-partner/<int:profile_id>/", approve_channel_partner, name="approve-channel-partner"),
    path("admin/approve-business-partner/<int:profile_id>/", approve_business_partner, name="approve-business-partner"),
]
