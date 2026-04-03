from django.core.management.base import BaseCommand
from core.models import ChannelPartnerProfile


class Command(BaseCommand):
    help = 'List all channel partners pending approval'

    def handle(self, *args, **options):
        pending_partners = ChannelPartnerProfile.objects.filter(
            approval_status='PENDING'
        ).select_related('user')
        
        if not pending_partners.exists():
            self.stdout.write(self.style.SUCCESS('No pending approvals'))
            return
        
        self.stdout.write(self.style.WARNING(
            f'\n{pending_partners.count()} Channel Partner(s) Pending Approval:\n'
        ))
        
        for profile in pending_partners:
            self.stdout.write(
                f"  • {profile.user.email} | "
                f"Agent Code: {profile.agent_code or 'Not Set'} | "
                f"Company: {profile.company_name or 'Not Set'} | "
                f"Joined: {profile.joined_date}"
            )
        
        self.stdout.write(self.style.SUCCESS(
            '\nUse Django Admin to approve or reject these registrations.'
        ))
