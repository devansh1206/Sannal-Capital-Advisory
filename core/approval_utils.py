"""
Utility functions for channel partner approval workflow.
"""
from django.core.mail import send_mail
from django.conf import settings
from core.models import ChannelPartnerProfile, CustomUser


def get_pending_approvals():
    """Get all channel partners pending approval."""
    return ChannelPartnerProfile.objects.filter(
        approval_status='PENDING'
    ).select_related('user').order_by('-joined_date')


def get_approval_managers():
    """Get all business partners who can approve channel partners."""
    return CustomUser.objects.filter(
        user_type='BUSINESS_PARTNER',
        is_active=True,
        business_partner_profile__can_manage_partners=True
    )


def notify_new_registration(channel_partner_profile):
    """
    Notify management about new channel partner registration.
    This can be extended to send emails, Slack notifications, etc.
    """
    managers = get_approval_managers()
    
    if not managers.exists():
        # Fallback to superusers
        managers = CustomUser.objects.filter(is_superuser=True, is_active=True)
    
    # Prepare notification message
    subject = f"New Channel Partner Registration: {channel_partner_profile.user.email}"
    message = f"""
A new channel partner has registered and is pending approval:

Email: {channel_partner_profile.user.email}
Company: {channel_partner_profile.company_name or 'Not provided'}
Agent Code: {channel_partner_profile.agent_code or 'Not set'}
Phone: {channel_partner_profile.user.phone or 'Not provided'}
Joined Date: {channel_partner_profile.joined_date}

Please review and approve/reject this registration in the admin panel.
"""
    
    # Send email to all managers
    recipient_list = [manager.email for manager in managers if manager.email]
    
    if recipient_list:
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@example.com',
                recipient_list=recipient_list,
                fail_silently=True,
            )
        except Exception as e:
            print(f"Failed to send notification email: {e}")


def notify_approval_decision(channel_partner_profile, approved=True):
    """
    Notify channel partner about approval/rejection decision.
    """
    if not channel_partner_profile.user.email:
        return
    
    if approved:
        subject = "Your Channel Partner Registration has been Approved!"
        message = f"""
Dear {channel_partner_profile.user.username},

Congratulations! Your channel partner registration has been approved.

You can now log in and start using your account.

Agent Code: {channel_partner_profile.agent_code}
Approval Date: {channel_partner_profile.approved_at}

Best regards,
The Team
"""
    else:
        subject = "Your Channel Partner Registration Status"
        message = f"""
Dear {channel_partner_profile.user.username},

Thank you for your interest in becoming a channel partner.

Unfortunately, your registration could not be approved at this time.

{f'Reason: {channel_partner_profile.rejection_reason}' if channel_partner_profile.rejection_reason else ''}

If you have any questions, please contact our support team.

Best regards,
The Team
"""
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@example.com',
            recipient_list=[channel_partner_profile.user.email],
            fail_silently=True,
        )
    except Exception as e:
        print(f"Failed to send decision email: {e}")
