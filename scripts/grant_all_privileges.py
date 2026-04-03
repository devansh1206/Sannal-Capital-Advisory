import os
import sys

# ensure project root is on sys.path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.db import transaction

from core.models import BusinessPartnerProfile

User = get_user_model()
EMAIL = 'devanshchauhan08@gmail.com'

user = User.objects.filter(email=EMAIL).first()
if not user:
    print('NO_USER')
    raise SystemExit(1)

with transaction.atomic():
    user.is_superuser = True
    user.is_staff = True
    user.is_active = True
    user.user_type = 'BUSINESS_PARTNER'
    user.business_role = 'ADMIN'
    if not user.username:
        user.username = 'devansh'
    user.save()

    # grant all permissions explicitly
    perms = list(Permission.objects.all())
    user.user_permissions.set(perms)

    # create or update BusinessPartnerProfile and give full internal permissions
    bp, created = BusinessPartnerProfile.objects.get_or_create(user=user)
    bp.can_approve_loans = True
    bp.can_manage_partners = True
    bp.can_view_reports = True
    bp.can_manage_finances = True
    if not bp.employee_id:
        bp.employee_id = 'ADMIN-001'
    bp.save()

print('DONE', user.email)
