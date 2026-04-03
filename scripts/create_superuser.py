import os
import django
import sys

# ensure project root is on sys.path so `config` module can be imported
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.db import IntegrityError

User = get_user_model()

EMAIL = 'devanshchauhan08@gmail.com'
PASSWORD = 'Sannal@2026'
USERNAME = 'devansh'

try:
    user = User.objects.filter(email=EMAIL).first()
    if user:
        user.is_superuser = True
        user.is_staff = True
        user.is_active = True
        user.set_password(PASSWORD)
        user.username = user.username or USERNAME
        user.save()
        print('UPDATED', user.id, user.email)
    else:
        # create_superuser typically expects username in REQUIRED_FIELDS
        user = User.objects.create_superuser(email=EMAIL, username=USERNAME, password=PASSWORD)
        user.is_active = True
        user.save()
        print('CREATED', user.id, user.email)
except IntegrityError as e:
    print('INTEGRITY_ERROR', e)
except Exception as e:
    print('ERROR', type(e).__name__, str(e))
