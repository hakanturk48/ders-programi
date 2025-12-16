from django.urls import path
from . import views
from .views import programs_by_unit_api

app_name = 'academic'

urlpatterns = [path('programs-by-unit/<int:unit_id>/', programs_by_unit_api, name='programs_by_unit_api'),]
