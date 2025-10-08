import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myapp.settings')  # Ajusta si tu settings.py está en otra carpeta

application = get_wsgi_application()