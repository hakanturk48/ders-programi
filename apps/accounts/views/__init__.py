"""
Accounts views
"""
from .auth import login_view, logout_view
from .registration import register_view, registration_pending_view
from .dashboard import dashboard_view
from .program_table import user_program_table_view
from .schedule import (
    schedule_list_view,
    schedule_create_view,
    schedule_edit_view,
    schedule_delete_view,
)
from .excel import excel_upload_view, excel_template_download
from .bulk_upload import bulk_course_upload, bulk_course_upload_preview
from .course import (
    user_course_list,
    user_course_create,
    user_course_edit,
    user_course_delete,
)
from .section import (
    user_course_detail,
    user_section_create,
    user_section_edit,
    user_section_delete,
)
from .password_reset import (
    CustomPasswordResetView,
    CustomPasswordResetDoneView,
    CustomPasswordResetConfirmView,
    CustomPasswordResetCompleteView,
)

__all__ = [
    'login_view',
    'logout_view',
    'register_view',
    'registration_pending_view',
    'dashboard_view',
    'user_program_table_view',
    'schedule_list_view',
    'schedule_create_view',
    'schedule_edit_view',
    'schedule_delete_view',
    'excel_upload_view',
    'excel_template_download',
    'bulk_course_upload',
    'bulk_course_upload_preview',
    'user_course_list',
    'user_course_create',
    'user_course_edit',
    'user_course_delete',
    'user_course_detail',
    'user_section_create',
    'user_section_edit',
    'user_section_delete',
    'CustomPasswordResetView',
    'CustomPasswordResetDoneView',
    'CustomPasswordResetConfirmView',
    'CustomPasswordResetCompleteView',
]