from django.urls import path
from . import views

urlpatterns = [
    path('', views.reminder_list, name='reminder_list'),
    path('register/', views.register, name='register'),

    # Kategorijos
    path('category/new/', views.create_category, name='create_category'),
    path('category/<int:category_id>/', views.category_detail, name='category_detail'),
    path('category/<int:category_id>/delete/', views.delete_category, name='delete_category'),
    path('category/<int:category_id>/share/', views.share_category, name='share_category'),

    path('category/<int:category_id>/new-reminder/', views.create_reminder, name='create_reminder'),
    path('reminder/<int:pk>/', views.reminder_detail, name='reminder_detail'),
    path('reminder/<int:pk>/edit/', views.edit_reminder, name='edit_reminder'),
    path('reminder/<int:pk>/complete/', views.complete_reminder, name='complete_reminder'),
    path('reminder/<int:pk>/delete/', views.delete_reminder, name='delete_reminder'),
]