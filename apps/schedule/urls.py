"""
Schedule app URLs - Form API ile genişletilmiş
"""
from django.urls import path
from .views import schedule_table_view, program_list_view
from .views.api_views import (
    schedule_list_api,
    schedule_move,
    schedule_create,
    schedule_update,
    schedule_delete,
    conflict_check_api,
    get_form_data,
    get_schedule_detail,
)

app_name = 'schedule'

urlpatterns = [
    # Program listesi
    path('', program_list_view, name='program_list'),
    
    # Tablo görünümü
    path('table/<int:program_id>/', schedule_table_view, name='table'),
    
    # API Endpoints
    path('api/schedules/', schedule_list_api, name='api_list'),
    path('api/schedules/move/', schedule_move, name='api_move'),
    path('api/schedules/create/', schedule_create, name='api_create'),
    path('api/schedules/<int:schedule_id>/update/', schedule_update, name='api_update'),
    path('api/schedules/<int:schedule_id>/delete/', schedule_delete, name='api_delete'),
    path('api/schedules/<int:schedule_id>/detail/', get_schedule_detail, name='api_detail'),
    path('api/conflict-check/', conflict_check_api, name='api_conflict'),
    path('api/form-data/', get_form_data, name='api_form_data'),
]