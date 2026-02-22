from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    last_reset = models.DateField(auto_now_add=True)

class Appliance(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

class UsageLog(models.Model):
    appliance = models.ForeignKey(Appliance, on_delete=models.CASCADE)
    kwh = models.FloatField()
    hours = models.FloatField()
    grid_percentage = models.FloatField()
    entry_date = models.DateField()
