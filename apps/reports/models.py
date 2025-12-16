"""
Reports app models
Proxy modeller - sadece admin panelinde link göstermek için
"""
from django.db import models


class ClassroomAvailability(models.Model):
    """
    Boş Derslik Arama
    Proxy model - veritabanı tablosu yok, sadece admin link
    """
    
    class Meta:
        managed = False  # Migration oluşturma
        db_table = ''    # Tablo yok
        verbose_name = 'Boş Derslik Arama'
        verbose_name_plural = 'Boş Derslik Arama'
        app_label = 'reports'