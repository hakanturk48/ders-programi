"""
Reports URL Configuration
"""
from django.urls import path
from .views import classroom

app_name = 'reports'

urlpatterns = [
    # Boş Derslik Arama
    path('classroom-availability/', 
         classroom.classroom_availability, 
         name='classroom_availability'),
    
    # Derslik Programı Detayı (Modal için)
    path('classroom/<int:classroom_id>/schedule/', 
         classroom.classroom_schedule_detail, 
         name='classroom_schedule_detail'),
]