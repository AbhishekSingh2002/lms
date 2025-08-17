import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# Test basic Django functionality
from django.conf import settings
print("Django settings module:", settings.SETTINGS_MODULE)
print("DEBUG mode:", settings.DEBUG)
print("Installed apps:", [app for app in settings.INSTALLED_APPS if not app.startswith('django.')])
