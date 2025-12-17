"""
WSGI config for bill_management project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os
import sys

path = '/home/Ganesh7756/bill_management'
if path not in sys.path:
    sys.path.append(path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'bill_management.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()