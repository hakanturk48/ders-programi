"""
Schedule app models
Ders programı modelleri - SİSTEMİN KALBI
"""
from django.db import models
from django.contrib.auth import get_user_model
from apps.courses.models import CourseSection, AcademicPeriod
from apps.resources.models import Classroom, Building
from apps.academic.models import AcademicUnit, Program, Campus
from smart_selects.db_fields import ChainedForeignKey

User = get_user_model()


class TimeSlot(models.Model):
    """
    Zaman Dilimi modeli
    Haftanın günleri ve saat aralıklarını temsil eder
    """
    DAY_CHOICES = [
        ('PAZARTESI', 'Pazartesi'),
        ('SALI', 'Salı'),
        ('CARSAMBA', 'Çarşamba'),
        ('PERSEMBE', 'Perşembe'),
        ('CUMA', 'Cuma'),
        ('CUMARTESI', 'Cumartesi'),
    ]
    
    day = models.CharField(
        max_length=20,
        choices=DAY_CHOICES,
        verbose_name='Gün'
    )
    
    start_time = models.TimeField(
        verbose_name='Başlangıç Saati'
    )
    
    end_time = models.TimeField(
        verbose_name='Bitiş Saati'
    )
    
    slot_order = models.PositiveSmallIntegerField(
        verbose_name='Sıra',
        help_text='Tabloda gösterim sırası'
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name='Aktif'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Oluşturulma Tarihi'
    )
    
    class Meta:
        verbose_name = 'Zaman Dilimi'
        verbose_name_plural = 'Zaman Dilimleri'
        ordering = ['slot_order', 'day', 'start_time']
        unique_together = ['day', 'start_time', 'end_time']
        indexes = [
            models.Index(fields=['day', 'start_time']),
            models.Index(fields=['slot_order']),
        ]
    
    def __str__(self):
        return f"{self.get_day_display()} {self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}"
    
    def clean(self):
        """Validasyon: Bitiş saati başlangıçtan sonra olmalı"""
        from django.core.exceptions import ValidationError
        if self.end_time <= self.start_time:
            raise ValidationError('Bitiş saati başlangıç saatinden sonra olmalıdır.')


class Schedule(models.Model):
    """
    Ders Programı modeli
    Ders şubelerinin haftalık programını tutar
    """
    
    DAY_CHOICES = [
        ('PAZARTESI', 'Pazartesi'),
        ('SALI', 'Salı'),
        ('CARSAMBA', 'Çarşamba'),
        ('PERSEMBE', 'Perşembe'),
        ('CUMA', 'Cuma'),
        ('CUMARTESI', 'Cumartesi'),
        ('PAZAR', 'Pazar'),
    ]
    
    # === AKADEMİK PROGRAM SEÇİMİ (Hiyerarşik) ===
    
    academic_unit = models.ForeignKey(
        AcademicUnit,
        on_delete=models.PROTECT,
        verbose_name='Akademik Birim',
        help_text='Önce akademik birimi seçin'
    )
    
    program = ChainedForeignKey(
        Program,
        chained_field="academic_unit",
        chained_model_field="academic_unit",
        show_all=False,
        auto_choose=True,
        sort=True,
        on_delete=models.PROTECT,
        verbose_name='Program',
        help_text='Akademik birime göre filtrelenir'
    )
    
    course_section = ChainedForeignKey(
        CourseSection,
        chained_field="program",
        chained_model_field="course__program",
        show_all=False,
        sort=True,
        on_delete=models.CASCADE,
        related_name='schedules',
        verbose_name='Ders Şubesi',
        help_text='Programa göre filtrelenir'
    )
    
    academic_period = models.ForeignKey(
        AcademicPeriod,
        on_delete=models.PROTECT,
        related_name='schedules',
        verbose_name='Akademik Dönem'
    )
    
    # === ZAMAN BİLGİLERİ ===
    
    day = models.CharField(
        max_length=20,
        choices=DAY_CHOICES,
        verbose_name='Gün'
    )
    
    # Başlama ve Bitiş Saatleri - TimeField olarak geri döndü
    start_time = models.TimeField(
        verbose_name='Başlama Saati',
        help_text='Örn: 08:30'
    )
    
    end_time = models.TimeField(
        verbose_name='Bitiş Saati',
        help_text='Örn: 09:20'
    )
    
    # === MEKAN BİLGİSİ (Hiyerarşik) ===
    
    campus = models.ForeignKey(
        Campus,
        on_delete=models.PROTECT,
        verbose_name='Kampüs',
        help_text='Önce kampüsü seçin'
    )
    
    building = ChainedForeignKey(
        Building,
        chained_field="campus",
        chained_model_field="campus",
        show_all=False,
        auto_choose=True,
        sort=True,
        on_delete=models.PROTECT,
        verbose_name='Bina',
        help_text='Kampüse göre filtrelenir'
    )
    
    classroom = ChainedForeignKey(
        Classroom,
        chained_field="building",
        chained_model_field="building",
        show_all=False,
        sort=True,
        on_delete=models.PROTECT,
        related_name='schedules',
        verbose_name='Derslik',
        help_text='Binaya göre filtrelenir'
    )
    
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_schedules',
        verbose_name='Oluşturan'
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Oluşturulma Tarihi'
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Güncellenme Tarihi'
    )
    
    class Meta:
        verbose_name = 'Ders Programı'
        verbose_name_plural = 'Ders Programları'
        ordering = ['academic_period', 'day', 'start_time']
        
        indexes = [
            models.Index(fields=['classroom', 'day', 'start_time', 'academic_period']),
            models.Index(fields=['course_section', 'academic_period']),
            models.Index(fields=['academic_period']),
            models.Index(fields=['day']),
        ]
    
    def __str__(self):
        return (f"{self.course_section} - {self.classroom.name} - "
                f"{self.get_day_display()} {self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}")
    
    def get_instructor(self):
        """Dersi veren öğretim elemanını döndürür"""
        return self.course_section.instructor
    
    def get_course(self):
        """Dersi döndürür"""
        return self.course_section.course
    
    def get_program(self):
        """Programı döndürür"""
        return self.course_section.course.program
    
    def clean(self):
        """Validasyon: Kayıt öncesi çakışma kontrolü"""
        from django.core.exceptions import ValidationError
        
        # Derslik aktif mi kontrol et
        if not self.classroom.is_active:
            raise ValidationError(f'{self.classroom.name} dersliği aktif değil.')
        
        # Öğretim elemanı aktif mi kontrol et
        if not self.course_section.instructor.is_active:
            raise ValidationError(f'{self.course_section.instructor} aktif değil.')
        
        # Bitiş saati başlangıçtan sonra mı kontrol et
        if self.end_time <= self.start_time:
            raise ValidationError('Bitiş saati başlangıç saatinden sonra olmalıdır.')
    
    def save(self, *args, **kwargs):
        """Kaydetme öncesi validasyon"""
        self.full_clean()
        super().save(*args, **kwargs)


class ProgramPermission(models.Model):
    """
    Kullanıcı-Program İzin İlişkisi
    Bir kullanıcının hangi programları düzenleyebileceğini belirtir
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='program_permissions',
        verbose_name='Kullanıcı'
    )
    
    program = models.ForeignKey(
        Program,
        on_delete=models.CASCADE,
        related_name='user_permissions',
        verbose_name='Program'
    )
    
    can_edit = models.BooleanField(
        default=False,
        verbose_name='Düzenleme İzni'
    )
    
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_permissions',
        verbose_name='Onaylayan'
    )


# ============================================
# ❌ ProgramPermission KALDIRILDI
# ============================================
# Artık accounts.UserProgramPermission kullanılıyor
# İki modelin aynı işi yapması karışıklığa yol açıyordu