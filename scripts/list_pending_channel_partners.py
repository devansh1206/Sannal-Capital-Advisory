import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
django.setup()
from core.models import ChannelPartnerProfile
pending = ChannelPartnerProfile.objects.filter(approval_status='PENDING')
for p in pending:
    print(f"ID: {p.id}, Email: {p.user.email}, Company: {p.company_name}, Status: {p.approval_status}")
if not pending:
    print('NO_PENDING')
