from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=100)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_categories')
    #shared variantas su kitais
    shared_with = models.ManyToManyField(User, related_name='shared_categories', blank=True)
    color = models.CharField(max_length=7, default="#3498db")

    def pending_count(self):
        return self.reminders.filter(is_completed=False).count()

    def __str__(self):
        return f"{self.name} (Savininkas: {self.owner.username})"


class Reminder(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='reminders')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    link = models.URLField(max_length=500, blank=True, null=True)
    image = models.ImageField(upload_to='reminders/', blank=True, null=True)
    completion_note = models.CharField(max_length=255, blank=True, null=True, verbose_name="Pastaba/Kaina")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_reminders')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_reminders')

    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)

    location_name = models.CharField(max_length=255, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    def __str__(self):
        return self.title