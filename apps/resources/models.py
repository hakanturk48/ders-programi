"""
Resources app models
Kaynaklar için modeller: Bina, Derslik, Öğretim Elemanı
"""
from django.db import models
from apps.academic.models import Campus, AcademicUnit
from smart_selects.db_fields import ChainedForeignKey


class Building(models.Model):
    """
    Bina modeli
    Kampüslerdeki binaları temsil eder
    """
    # Bina adı (örn: "A Blok", "Merkez Bina")
    name = models.CharField(
        max_length=100,
        verbose_name='Bina Adı'
    )
    
    # Bina kodu (örn: "A", "MERKEZ")
    code = models.CharField(
        max_length=20,
        verbose_name='Bina Kodu'
    )
    
    # Bağlı olduğu kampüs
    campus = models.ForeignKey(
        Campus,
        on_delete=models.PROTECT,
        related_name='buildings',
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
        verbose_name = 'Bina'
        verbose_name_plural = 'Binalar'
        ordering = ['campus', 'name']
        unique_together = ['code', 'campus']  # Aynı kampüste aynı kod olamaz
        indexes = [
            models.Index(fields=['campus', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.campus.name})"


class Classroom(models.Model):
    """
    Derslik modeli
    Dersliklerin/Sınıfların bilgilerini tutar
    """
    ROOM_TYPE_CHOICES = [
        ('SINIF', 'Sınıf'),
        ('AMFI', 'Amfi'),
        ('LAB', 'Laboratuvar'),
        ('ATOLYE', 'Atölye'),
    ]
    
    FLOOR_CHOICES = [
        ('-2', '-2'),
        ('-1', '-1'),
        ('Zemin', 'Zemin'),
        ('1', '1'),
        ('2', '2'),
        ('3', '3'),
        ('4', '4'),
        ('5', '5'),
        ('6', '6'),
        ('7', '7'),
    ]
    
    # Derslik adı (örn: "A-101")
    name = models.CharField(
        max_length=100,
        verbose_name='Derslik Adı'
    )
    
    # Derslik kodu (örn: "A101")
    code = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Derslik Kodu'
    )
    
    # Kapasite
    capacity = models.PositiveIntegerField(
        verbose_name='Kapasite',
        help_text='Dersliğin öğrenci kapasitesi'
    )
    
    # Derslik türü
    room_type = models.CharField(
        max_length=20,
        choices=ROOM_TYPE_CHOICES,
        default='SINIF',
        verbose_name='Derslik Türü'
    )
    
    # Bağlı olduğu kampüs (ÖNCELİKLE TANIMLANMALI)
    campus = models.ForeignKey(
        Campus,
        on_delete=models.PROTECT,
        related_name='classrooms',
        verbose_name='Kampüs'
    )
    
    # Bina (ChainedForeignKey ile campus'a bağlı)
    building = ChainedForeignKey(
        Building,
        chained_field="campus",  # Hangi alana bağlı
        chained_model_field="campus",  # Building modelindeki hangi alan
        show_all=False,
        auto_choose=True,
        sort=True,
        on_delete=models.PROTECT,
        related_name='classrooms',
        verbose_name='Bina',
        help_text='Önce kampüs seçin, sonra bina listesi güncellenecek',
        null=True,
        blank=True
    )
    
    # Bina (eski string alan - SİLİNECEK)
    # building_old alanını artık kullanmıyoruz, silebiliriz
    
    # Kat bilgisi
    floor = models.CharField(
        max_length=20,
        choices=FLOOR_CHOICES,
        blank=True,
        verbose_name='Kat',
        help_text='Dersliğin bulunduğu kat'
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
        verbose_name = 'Derslik'
        verbose_name_plural = 'Derslikler'
        ordering = ['campus', 'building', 'name']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['room_type']),
            models.Index(fields=['campus', 'is_active']),
            models.Index(fields=['capacity']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.capacity} kişi)"
    
    def get_full_location(self):
        """Tam konum bilgisi döndürür"""
        location_parts = [self.campus.name]
        if self.building:
            location_parts.append(self.building)
        if self.floor:
            location_parts.append(f"{self.floor}. Kat")
        location_parts.append(self.name)
        return " - ".join(location_parts)


class Instructor(models.Model):
    """
    Öğretim Elemanı modeli
    Öğretim elemanlarının bilgilerini tutar
    """
    TITLE_CHOICES = [
        ('PROF', 'Prof. Dr.'),
        ('DOC', 'Doç. Dr.'),
        ('DR_OGR_UYESI', 'Dr. Öğr. Üyesi'),
        ('OGR_GOR', 'Öğr. Gör.'),
        ('OGR_GOR_DR', 'Öğr. Gör. Dr.'),
        ('ARS_GOR', 'Arş. Gör.'),
        ('ARS_GOR_DR', 'Arş. Gör. Dr.'),
        ('UZMAN', 'Uzman'),
    ]
    
    # Ad
    first_name = models.CharField(
        max_length=100,
        verbose_name='Ad'
    )
    
    # Soyad
    last_name = models.CharField(
        max_length=100,
        verbose_name='Soyad'
    )
    
    # Unvan
    title = models.CharField(
        max_length=20,
        choices=TITLE_CHOICES,
        verbose_name='Unvan'
    )
    
    # Bağlı olduğu akademik birim
    academic_unit = models.ForeignKey(
        AcademicUnit,
        on_delete=models.PROTECT,
        related_name='instructors',
        verbose_name='Akademik Birim'
    )
    
    # Bağlı olduğu program (ChainedForeignKey ile academic_unit'e bağlı)
    program = ChainedForeignKey(
        'academic.Program',
        chained_field="academic_unit",  # Hangi alana bağlı
        chained_model_field="academic_unit",  # Program modelindeki hangi alan
        show_all=False,  # academic_unit seçilmeden tüm programları gösterme
        auto_choose=True,  # Tek seçenek varsa otomatik seç
        sort=True,  # Alfabetik sırala
        on_delete=models.PROTECT,
        related_name='program_instructors',
        verbose_name='Program',
        help_text='Önce akademik birim seçin, sonra program listesi güncellenecek',
        null=True,
        blank=True
    )
    
    # E-posta
    email = models.EmailField(
        unique=True,
        verbose_name='E-posta'
    )
    
    # Telefon
    phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Telefon'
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
        verbose_name = 'Öğretim Elemanı'
        verbose_name_plural = 'Öğretim Elemanları'
        ordering = ['last_name', 'first_name']
        indexes = [
            models.Index(fields=['title']),
            models.Index(fields=['academic_unit', 'is_active']),
            models.Index(fields=['last_name', 'first_name']),
        ]
    
    def __str__(self):
        return f"{self.get_title_display()} {self.first_name} {self.last_name}"
    
    def get_full_name(self):
        """Tam ad döndürür"""
        return f"{self.first_name} {self.last_name}"
    
    def get_short_name(self):
        """Kısa ad döndürür (örn: "Ahmet Y.")"""
        return f"{self.first_name} {self.last_name[0]}."