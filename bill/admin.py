from django.contrib import admin
from .models import Bill, Profile

# Register models
admin.site.register(Bill)
admin.site.register(Profile)