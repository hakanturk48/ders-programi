"""
Academic app models
Akademik yapı için modeller: Kampüs, Akademik Birim, Program
"""
from django.db import models


class Campus(models.Model):
    """
    Kampüs modeli
    Üniversitenin farklı kampüslerini temsil eder
    """
    # Kampüs adı (örn: "Merkez Kampüs", "Kuzey Kampüs")
    name = models.CharField(
        max_length=200,
        verbose_name='Kampüs Adı'
    )
    
    # Kampüs kodu (örn: "MERKEZ", "KUZEY")
    code = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Kampüs Kodu'
    )
    
    # Adres bilgisi
    address = models.TextField(
        blank=True,
        verbose_name='Adres'
    )
    
    # Aktif/Pasif durumu
    is_active = models.BooleanField(
        default=True,
        verbose_name='Aktif'
    )
    
    # Oluşturulma tarihi
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Oluşturulma Tarihi'
    )
    
    # Güncellenme tarihi
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Güncellenme Tarihi'
    )
    
    class Meta:
        verbose_name = 'Kampüs'
        verbose_name_plural = 'Kampüsler'
        ordering = ['name']  # İsme göre sırala
        indexes = [
            models.Index(fields=['code']),  # Kod aramaları için hızlı indeks
            models.Index(fields=['is_active']),  # Aktif filtresi için
        ]
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class AcademicUnit(models.Model):
    """
    Akademik Birim modeli
    Fakülte, Yüksekokul, Meslek Yüksekokulu gibi birimleri temsil eder
    """
    UNIT_TYPE_CHOICES = [
        ('FAKULTE', 'Fakülte'),
        ('YUKSEKOKUL', 'Yüksekokul'),
        ('MYO', 'Meslek Yüksekokulu'),
        ('ENSTITU', 'Enstitü'),
        ('REKTORLUK', 'Rektörlüğe Bağlı Birim'),
    ]
    
    # Birim adı (örn: "Mühendislik Fakültesi")
    name = models.CharField(
        max_length=200,
        verbose_name='Birim Adı'
    )
    
    # Birim kodu (örn: "MUH")
    code = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Birim Kodu'
    )
    
    # Birim türü
    unit_type = models.CharField(
        max_length=20,
        choices=UNIT_TYPE_CHOICES,
        verbose_name='Birim Türü'
    )
    
    # Bağlı olduğu kampüs
    campus = models.ForeignKey(
        Campus,
        on_delete=models.PROTECT,  # Kampüs silinmesin diye koruma
        related_name='academic_units',
        verbose_name='Kampüs'
    )
    
    # Aktif/Pasif durumu
    is_active = models.BooleanField(
        default=True,
        verbose_name='Aktif'
    )
    
    # Oluşturulma tarihi
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Oluşturulma Tarihi'
    )
    
    # Güncellenme tarihi
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Güncellenme Tarihi'
    )
    
    class Meta:
        verbose_name = 'Akademik Birim'
        verbose_name_plural = 'Akademik Birimler'
        ordering = ['campus', 'name']  # Önce kampüs, sonra birim adı
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['unit_type']),
            models.Index(fields=['campus', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_unit_type_display()})"


class Program(models.Model):
    """
    Program modeli
    Bölüm/Program bilgilerini temsil eder (örn: Bilgisayar Mühendisliği)
    """
    PROGRAM_TYPE_CHOICES = [
        ('LISANS', 'Lisans'),
        ('ONLISANS', 'Önlisans'),
        ('YUKSEKLISANS', 'Yüksek Lisans'),
        ('DOKTORA', 'Doktora'),
    ]
    
    EDUCATION_TYPE_CHOICES = [
        ('NORMAL', 'Normal Öğretim'),
        ('IKINCI', 'İkinci Öğretim'),
    ]
    
    # Program adı (örn: "Bilgisayar Mühendisliği")
    name = models.CharField(
        max_length=200,
        verbose_name='Program Adı'
    )
    
    # Program kodu (örn: "BIL")
    code = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Program Kodu'
    )
    
    # Program türü (Lisans/Önlisans)
    program_type = models.CharField(
        max_length=20,
        choices=PROGRAM_TYPE_CHOICES,
        verbose_name='Program Türü'
    )
    
    # Öğretim türü (Normal/İkinci Öğretim)
    education_type = models.CharField(
        max_length=20,
        choices=EDUCATION_TYPE_CHOICES,
        default='NORMAL',
        verbose_name='Öğretim Türü'
    )
    
    # Bağlı olduğu akademik birim
    academic_unit = models.ForeignKey(
        AcademicUnit,
        on_delete=models.PROTECT,
        related_name='programs',
        verbose_name='Akademik Birim'
    )
    
    # Toplam dönem sayısı (2, 4, 6, 8)
    total_semesters = models.PositiveSmallIntegerField(
        choices=[
            (2, '2 Dönem'),
            (4, '4 Dönem'),
            (6, '6 Dönem'),
            (8, '8 Dönem'),
        ],
        default=8,
        verbose_name='Toplam Dönem'
    )
    
    # Aktif/Pasif durumu
    is_active = models.BooleanField(
        default=True,
        verbose_name='Aktif'
    )
    
    # Oluşturulma tarihi
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Oluşturulma Tarihi'
    )
    
    # Güncellenme tarihi
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Güncellenme Tarihi'
    )
    
    class Meta:
        verbose_name = 'Program'
        verbose_name_plural = 'Programlar'
        ordering = ['academic_unit', 'name']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['program_type']),
            models.Index(fields=['academic_unit', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_program_type_display()} - {self.get_education_type_display()})"
    
    def get_campus(self):
        """Programın hangi kampüste olduğunu döndürür"""
        return self.academic_unit.campus