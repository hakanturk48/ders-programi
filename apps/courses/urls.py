from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('bulk-upload/', views.bulk_course_upload, name='bulk_upload'),
    path('bulk-upload/preview/', views.bulk_course_upload_preview, name='bulk_upload_preview'),
]