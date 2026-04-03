from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

from .models import ChannelPartnerProfile
from .approval_utils import notify_new_registration, notify_approval_decision

CustomUser = get_user_model()


@receiver(post_save, sender=ChannelPartnerProfile)
def handle_channel_partner_creation(sender, instance, created, **kwargs):
    """
    Signal handler for new channel partner profile creation.
    Sets user to inactive until approved by management.
    """
    if created:
        # Set user as inactive until approved
        if instance.approval_status == 'PENDING':
            instance.user.is_active = False
            instance.user.save()
            # Notify management about new registration
            notify_new_registration(instance)


@receiver(post_save, sender=ChannelPartnerProfile)
def handle_approval_status_change(sender, instance, created, **kwargs):
    """
    Notify channel partner when their approval status changes.
    """
    if not created and instance.approval_status in ['APPROVED', 'REJECTED']:
        # Only send notification if status was just changed
        notify_approval_decision(
            instance, 
            approved=(instance.approval_status == 'APPROVED')
        )


@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Auto-create profile based on user type when a new user is created.
    For channel partners, they start with pending approval status.
    """
    if created:
        if instance.user_type == 'CHANNEL_PARTNER':
            # Create channel partner profile with pending approval
            if not hasattr(instance, 'channel_partner_profile'):
                # Generate a unique agent_code
                from .models import ChannelPartnerProfile
                import random, string
                def generate_unique_agent_code():
                    for _ in range(100):
                        code = 'AGENT-' + ''.join(random.choices(string.digits, k=6))
                        if not ChannelPartnerProfile.objects.filter(agent_code=code).exists():
                            return code
                    raise Exception('Could not generate unique agent_code')

                agent_code = generate_unique_agent_code()
                ChannelPartnerProfile.objects.create(
                    user=instance,
                    approval_status='PENDING',
                    agent_code=agent_code
                )
                # Ensure user is inactive until approved
                instance.is_active = False
                instance.save(update_fields=['is_active'])
        elif instance.user_type == 'CUSTOMER':
            # Customers are active by default and can access services immediately
            if not instance.is_active:
                instance.is_active = True
                instance.save(update_fields=['is_active'])
        # Note: BUSINESS_PARTNER profiles should be created manually by admins
