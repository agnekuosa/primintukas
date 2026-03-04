from django.contrib import admin
from .models import Category, Reminder

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'color')

@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'created_by', 'assigned_to', 'is_completed')
    list_filter = ('is_completed', 'category')