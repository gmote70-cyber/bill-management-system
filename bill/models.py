from django.db import models
from django.contrib.auth.models import User
from django.db import models
from django.contrib.auth.models import User
import datetime

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.CharField(max_length=100)

    def __str__(self):
        return self.user.username

class Bill(models.Model):
    attribute = models.CharField(max_length=100)
    item = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    service_charge = models.IntegerField(default=500)
    user_name = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    generated_by = models.ForeignKey(User, on_delete=models.CASCADE)
    generated_date = models.DateTimeField(auto_now_add=True)
    submit_date = models.DateField(default=datetime.date.today) 
    allocated_budget = models.DecimalField(
        max_digits=10, decimal_places=2, default=10000
    )

    def __str__(self):
        return self.item