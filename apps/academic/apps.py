from django.apps import AppConfig


class AcademicConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.academic'  # Bu satırı değiştirin
    verbose_name = 'Akademik Yapı'