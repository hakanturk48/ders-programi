"""
Accounts URL Configuration - COMPLETE
"""
from django.urls import path, include
from .views import (
    register_view,
    registration_pending_view,
    login_view,
    logout_view,
    dashboard_view,
    user_program_table_view,
    schedule_list_view,
    schedule_create_view,
    schedule_edit_view,
    schedule_delete_view,
    excel_upload_view,
    excel_template_download,
    bulk_course_upload,
    bulk_course_upload_preview,
    user_course_list,
    user_course_create,
    user_course_edit,
    user_course_delete,
    user_course_detail,
    user_section_create,
    user_section_edit,
    user_section_delete,
    # ŞİFRE SIFIRLAMA VIEW'LARI
    CustomPasswordResetView,
    CustomPasswordResetDoneView,
    CustomPasswordResetConfirmView,
    CustomPasswordResetCompleteView,
)

app_name = 'accounts'

urlpatterns = [
    # Kayıt
    path('register/', register_view, name='register'),
    path('registration-pending/', registration_pending_view, name='registration_pending'),
    
    # Giriş/Çıkış
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    
    # ========================================
    # ŞİFRE SIFIRLAMA
    # ========================================
    path('password-reset/', 
         CustomPasswordResetView.as_view(), 
         name='password_reset'),
    
    path('password-reset/done/', 
         CustomPasswordResetDoneView.as_view(), 
         name='password_reset_done'),
    
    path('password-reset-confirm/<uidb64>/<token>/', 
         CustomPasswordResetConfirmView.as_view(), 
         name='password_reset_confirm'),
    
    path('password-reset-complete/', 
         CustomPasswordResetCompleteView.as_view(), 
         name='password_reset_complete'),
    
    # Dashboard
    path('dashboard/', dashboard_view, name='dashboard'),
    
    # ✅ Program Yönetimi
    path('program/<int:program_id>/table/', user_program_table_view, name='program_table'),
    path('program/<int:program_id>/schedules/', schedule_list_view, name='schedule_list'),
    path('program/<int:program_id>/schedules/create/', schedule_create_view, name='schedule_create'),
    path('program/<int:program_id>/schedules/<int:schedule_id>/edit/', schedule_edit_view, name='schedule_edit'),
    path('program/<int:program_id>/schedules/<int:schedule_id>/delete/', schedule_delete_view, name='schedule_delete'),
    path('program/<int:program_id>/excel-upload/', excel_upload_view, name='excel_upload'),
    path('program/<int:program_id>/excel-template/', excel_template_download, name='excel_template'),
    
    # ✅ Course Management (Ders Yönetimi)
    path('program/<int:program_id>/courses/', user_course_list, name='user_course_list'),
    path('program/<int:program_id>/courses/create/', user_course_create, name='user_course_create'),
    path('program/<int:program_id>/courses/<int:course_id>/', user_course_detail, name='user_course_detail'),
    path('program/<int:program_id>/courses/<int:course_id>/edit/', user_course_edit, name='user_course_edit'),
    path('program/<int:program_id>/courses/<int:course_id>/delete/', user_course_delete, name='user_course_delete'),
    
    # ✅ CourseSection Management (Şube Yönetimi)
    path('program/<int:program_id>/courses/<int:course_id>/sections/create/', user_section_create, name='user_section_create'),
    path('program/<int:program_id>/courses/<int:course_id>/sections/<int:section_id>/edit/', user_section_edit, name='user_section_edit'),
    path('program/<int:program_id>/courses/<int:course_id>/sections/<int:section_id>/delete/', user_section_delete, name='user_section_delete'),
    
    # ✅ Bulk Upload (Excel ile toplu ders yükleme)
    path('bulk-upload/', bulk_course_upload, name='bulk_upload'),
    path('bulk-upload/preview/', bulk_course_upload_preview, name='bulk_upload_preview'),
    
    # ✅ Schedule API'lerini include et
    path('api/', include('apps.schedule.urls')),
]