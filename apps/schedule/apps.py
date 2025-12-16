from django.apps import AppConfig


class ScheduleConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.schedule'  # Bu satırı değiştirin
    verbose_name = 'Ders Programı'