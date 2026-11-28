"""
WSGI config for it_services project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from django.core.wsgi import get_wsgi_application

base_dir = Path(__file__).resolve().parent.parent
load_dotenv(base_dir / '.env', override=True)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'it_services.settings')

application = get_wsgi_application()
