from django.apps import AppConfig


class CoursesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.courses'  # Bu satırı değiştirin
    verbose_name = 'Dersler'