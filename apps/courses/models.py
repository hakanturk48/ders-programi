"""
Courses app models
Ders ve ders şubesi modelleri
"""
from django.db import models
from apps.academic.models import Program
from apps.resources.models import Instructor


# ============================================
# YENİ MODEL - ŞUBE TANIMLARI ✨
# ============================================

class SectionDefinition(models.Model):
    """
    Şube Tanımları
    Örnek: A, A1, A2, B, B1, C, vb.
    """
    name = models.CharField(
        max_length=10,
        unique=True,
        verbose_name='Şube Adı',
        help_text='Örnek: A, A1, A2, B, B1, C, vb.'
    )
    
    order = models.IntegerField(
        default=0,
        verbose_name='Sıralama',
        help_text='Listede görünme sırası (küçükten büyüğe)'
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name='Aktif mi?',
        help_text='Pasif şubeler seçim listelerinde görünmez'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Oluşturma Tarihi'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Güncelleme Tarihi'
    )
    
    class Meta:
        verbose_name = 'Şube Tanımı'
        verbose_name_plural = 'Şube Tanımları'
        ordering = ['order', 'name']
        db_table = 'section_definitions'
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Büyük harfe çevir
        self.name = self.name.strip().upper()
        super().save(*args, **kwargs)


# ============================================
# MEVCUT MODELLER
# ============================================

class AcademicPeriod(models.Model):
    """
    Akademik Dönem modeli
    Akademik yıl ve dönem bilgilerini tutar (örn: 2024-2025 Güz)
    """
    SEMESTER_CHOICES = [
        ('GUZ', 'Güz'),
        ('BAHAR', 'Bahar'),
        ('YAZ', 'Yaz'),
    ]
    
    # Akademik yıl (örn: "2024-2025")
    year = models.CharField(
        max_length=9,
        verbose_name='Akademik Yıl',
        help_text='Örn: 2024-2025'
    )
    
    # Dönem (Güz/Bahar/Yaz)
    semester = models.CharField(
        max_length=10,
        choices=SEMESTER_CHOICES,
        verbose_name='Dönem'
    )
    
    # Başlangıç tarihi
    start_date = models.DateField(
        verbose_name='Başlangıç Tarihi'
    )
    
    # Bitiş tarihi
    end_date = models.DateField(
        verbose_name='Bitiş Tarihi'
    )
    
    # Aktif dönem mi?
    is_current = models.BooleanField(
        default=False,
        verbose_name='Aktif Dönem',
        help_text='Aynı anda sadece bir dönem aktif olabilir'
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
        verbose_name = 'Akademik Dönem'
        verbose_name_plural = 'Akademik Dönemler'
        ordering = ['-year', '-semester']  # En yeni dönem önce
        unique_together = ['year', 'semester']  # Aynı yıl-dönem çifti tekrar edemez
        indexes = [
            models.Index(fields=['is_current']),
            models.Index(fields=['year', 'semester']),
        ]
    
    def __str__(self):
        return f"{self.year} {self.get_semester_display()}"
    
    def save(self, *args, **kwargs):
        """
        Kaydetme sırasında is_current kontrolü
        Eğer bu dönem aktif yapılıyorsa, diğerlerini pasif yap
        """
        if self.is_current:
            # Diğer tüm dönemleri pasif yap
            AcademicPeriod.objects.exclude(id=self.id).update(is_current=False)
        super().save(*args, **kwargs)


class Course(models.Model):
    """
    Ders modeli
    Müfredat derslerini temsil eder
    """
    COURSE_TYPE_CHOICES = [
        ('ZORUNLU', 'Zorunlu'),
        ('SECMELI', 'Seçmeli'),
    ]
    
    # Ders kodu (örn: "BIL101")
    code = models.CharField(
        max_length=20,
        verbose_name='Ders Kodu'
    )
    
    # Ders adı (örn: "Programlama I")
    name = models.CharField(
        max_length=200,
        verbose_name='Ders Adı'
    )
    
    # Bağlı olduğu program
    program = models.ForeignKey(
        Program,
        on_delete=models.PROTECT,
        related_name='courses',
        verbose_name='Program'
    )
    
    # Dönem/Yarıyıl (1-8)
    semester = models.PositiveSmallIntegerField(
        choices=[(i, f'{i}. Yarıyıl') for i in range(1, 9)],
        verbose_name='Yarıyıl'
    )
    
    # Teorik saat
    theory_hours = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Teorik Saat'
    )
    
    # Uygulama saati
    practice_hours = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Uygulama Saati'
    )
    
    # Kredi
    credit = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='Kredi'
    )
    
    # AKTS
    ects = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='AKTS'
    )
    
    # Ders türü
    course_type = models.CharField(
        max_length=20,
        choices=COURSE_TYPE_CHOICES,
        default='ZORUNLU',
        verbose_name='Ders Türü'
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
        verbose_name = 'Ders'
        verbose_name_plural = 'Dersler'
        ordering = ['program', 'semester', 'code']
        unique_together = ['code', 'program']  # Aynı programda aynı ders kodu olamaz
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['program', 'semester']),
            models.Index(fields=['course_type']),
        ]
    
    def __str__(self):
        return f"{self.code} - {self.name}"
    
    def get_total_hours(self):
        """Toplam ders saati"""
        return self.theory_hours + self.practice_hours


class CourseSection(models.Model):
    """
    Ders Şubesi modeli
    Bir dersin şubelerini temsil eder (örn: BIL101-A, BIL101-B)
    """
    # Bağlı olduğu ders
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='sections',
        verbose_name='Ders'
    )
    
    # Şube (tanımlı şubelerden seçim)
    section_name = models.ForeignKey(
        SectionDefinition,
        on_delete=models.PROTECT,
        verbose_name='Şube',
        help_text='Tanımlı şubelerden seçin',
        related_name='course_sections',
        limit_choices_to={'is_active': True}  # Sadece aktif şubeler
    )
    
    # Dersi veren öğretim elemanı
    instructor = models.ForeignKey(
        Instructor,
        on_delete=models.PROTECT,
        related_name='course_sections',
        verbose_name='Öğretim Elemanı'
    )
    
    # Kontenjan
    quota = models.PositiveIntegerField(
        default=0,
        verbose_name='Kontenjan'
    )
    
    # Akademik dönem
    academic_period = models.ForeignKey(
        AcademicPeriod,
        on_delete=models.PROTECT,
        related_name='course_sections',
        verbose_name='Akademik Dönem'
    )
    
    # Aktif/Pasif durumu
    is_active = models.BooleanField(
        default=True,
        verbose_name='Aktif'
    )
    
    # Ders yükü sıfırlanacak mı?
    reset_load = models.BooleanField(
        default=False,
        verbose_name='Ders Yükü Sıfırlanacak mı?',
        help_text='Evet ise işaretleyin'
    )
    
    # Uzaktan eğitim mi?
    is_online = models.BooleanField(
        default=False,
        verbose_name='Uzaktan Eğitim mi?',
        help_text='Evet ise işaretleyin'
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
        verbose_name = 'Ders Şubesi'
        verbose_name_plural = 'Ders Şubeleri'
        ordering = ['course', 'section_name']
        unique_together = ['course', 'section_name', 'academic_period']
        indexes = [
            models.Index(fields=['course', 'academic_period']),
            models.Index(fields=['instructor', 'academic_period']),
        ]
    
    def __str__(self):
        """Admin dropdown'ında görünecek metin - Ders kodu + Ders adı + Şube + Öğretim Elemanı"""
        return f"{self.course.code} - {self.course.name} - Şube {self.section_name.name} ({self.instructor.get_short_name()})"
    
    def get_full_name(self):
        """Tam şube bilgisi"""
        return f"{self.course.name} - {self.section_name.name} Şubesi"