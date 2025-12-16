"""
Accounts app models
Kullanıcı yönetimi ve yetkilendirme modelleri
"""
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone


class CustomUserManager(BaseUserManager):
    """
    CustomUser için özel manager
    Email ile kullanıcı oluşturur
    """
    
    def create_user(self, email, password=None, **extra_fields):
        """Normal kullanıcı oluştur"""
        if not email:
            raise ValueError('Email adresi zorunludur')
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """Superuser oluştur"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_approved', True)
        extra_fields.setdefault('role', 'admin')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser is_staff=True olmalı')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser is_superuser=True olmalı')
        
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):
    """
    Özelleştirilmiş kullanıcı modeli
    Email ile giriş, rol bazlı yetkilendirme
    """
    
    # Temel Bilgiler
    username = None  # Username kullanmıyoruz, email ile giriş
    email = models.EmailField('Email Adresi', unique=True)
    phone = models.CharField('Telefon', max_length=20, blank=True)
    title = models.CharField('Unvan', max_length=100, blank=True, help_text='Dr., Prof., Doç., vb.')
    
    # Akademik Bilgiler
    academic_unit = models.ForeignKey(
        'academic.AcademicUnit',
        verbose_name='Akademik Birim',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users'
    )
    department = models.CharField('Bölüm', max_length=200, blank=True)
    
    # Rol ve Onay
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('program_sorumlusu', 'Program Sorumlusu'),
        ('goruntuleyici', 'Görüntüleyici'),
    ]
    role = models.CharField('Rol', max_length=20, choices=ROLE_CHOICES, default='goruntuleyici')
    
    is_approved = models.BooleanField('Onaylandı mı?', default=False)
    approved_by = models.ForeignKey(
        'self',
        verbose_name='Onaylayan',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='approved_users'
    )
    approved_at = models.DateTimeField('Onay Tarihi', null=True, blank=True)
    rejection_reason = models.TextField('Red Nedeni', blank=True)
    
    # Profil
    profile_photo = models.ImageField(
        'Profil Fotoğrafı',
        upload_to='profiles/%Y/%m/',
        blank=True,
        null=True
    )
    bio = models.TextField('Hakkımda', blank=True)
    
    # Tarihler ve Log
    created_at = models.DateTimeField('Kayıt Tarihi', auto_now_add=True)
    updated_at = models.DateTimeField('Güncellenme Tarihi', auto_now=True)
    last_login_ip = models.GenericIPAddressField('Son Giriş IP', null=True, blank=True)
    
    objects = CustomUserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']
    
    class Meta:
        verbose_name = 'Kullanıcı'
        verbose_name_plural = 'Kullanıcılar'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"
    
    def get_full_name(self):
        """Tam ad döndür"""
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name if full_name else self.email
    
    def get_short_name(self):
        """Kısa ad döndür"""
        return self.first_name or self.email
    
    def is_admin_role(self):
        """Admin rolü mü?"""
        return self.role == 'admin' or self.is_superuser
    
    def is_program_sorumlusu(self):
        """Program sorumlusu mu?"""
        return self.role == 'program_sorumlusu'
    
    def is_goruntuleyici(self):
        """Görüntüleyici mi?"""
        return self.role == 'goruntuleyici'
    
    def can_edit_program(self, program):
        """Belirli bir programı düzenleyebilir mi?"""
        if self.is_admin_role():
            return True
        
        if self.is_program_sorumlusu():
            return self.account_program_permissions.filter(
                program=program,
                is_approved=True,
                can_edit=True
            ).exists()
        
        return False


class UserProgramPermission(models.Model):
    """
    Kullanıcı - Program İzin İlişkisi
    Hangi kullanıcının hangi programda ne yapabileceğini tanımlar
    
    ⚠️ NOT: schedule.ProgramPermission ile karışmaması için
    related_name'ler 'account_' ön ekiyle başlar
    """
    
    user = models.ForeignKey(
        CustomUser,
        verbose_name='Kullanıcı',
        on_delete=models.CASCADE,
        related_name='account_program_permissions'  # ✅ DEĞİŞTİ
    )
    program = models.ForeignKey(
        'academic.Program',
        verbose_name='Program',
        on_delete=models.CASCADE,
        related_name='account_user_permissions'  # ✅ DEĞİŞTİ
    )
    
    # İzinler
    can_view = models.BooleanField('Görüntüleyebilir', default=True)
    can_edit = models.BooleanField('Düzenleyebilir', default=False)
    can_delete = models.BooleanField('Silebilir', default=False)
    
    # Onay Süreci
    requested_at = models.DateTimeField('Talep Tarihi', auto_now_add=True)
    is_approved = models.BooleanField('Onaylandı mı?', default=False)
    approved_by = models.ForeignKey(
        CustomUser,
        verbose_name='Onaylayan',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='account_approved_permissions'  # ✅ DEĞİŞTİ
    )
    approved_at = models.DateTimeField('Onay Tarihi', null=True, blank=True)
    rejection_reason = models.TextField('Red Nedeni', blank=True)
    
    class Meta:
        unique_together = ['user', 'program']
        verbose_name = 'Kullanıcı Program İzni'
        verbose_name_plural = 'Kullanıcı Program İzinleri'
        ordering = ['-requested_at']
    
    def __str__(self):
        status = "✓" if self.is_approved else "⏳"
        return f"{status} {self.user.get_full_name()} → {self.program.name}"
    
    def approve(self, approved_by_user):
        """İzni onayla"""
        self.is_approved = True
        self.approved_by = approved_by_user
        self.approved_at = timezone.now()
        self.rejection_reason = ''
        self.save()
    
    def reject(self, rejected_by_user, reason=''):
        """İzni reddet"""
        self.is_approved = False
        self.approved_by = rejected_by_user
        self.approved_at = timezone.now()
        self.rejection_reason = reason
        self.save()


class ChangeRequest(models.Model):
    """
    Değişiklik Talebi
    Görüntüleyici rolündeki kullanıcıların ders programı değişikliği talepleri
    """
    
    # Talep Sahibi
    user = models.ForeignKey(
        CustomUser,
        verbose_name='Talep Eden',
        on_delete=models.CASCADE,
        related_name='change_requests'
    )
    program = models.ForeignKey(
        'academic.Program',
        verbose_name='Program',
        on_delete=models.CASCADE,
        related_name='change_requests'  # ✅ EKLENDÄ°
    )
    
    # Değişiklik Detayları
    CHANGE_TYPE_CHOICES = [
        ('CREATE', 'Yeni Ders Ekle'),
        ('UPDATE', 'Ders Güncelle'),
        ('DELETE', 'Ders Sil'),
    ]
    change_type = models.CharField('İşlem Türü', max_length=10, choices=CHANGE_TYPE_CHOICES)
    
    # İlgili Ders
    schedule = models.ForeignKey(
        'schedule.Schedule',
        verbose_name='Ders',
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        help_text='UPDATE ve DELETE için zorunlu'
    )
    
    # Eski ve Yeni Data (JSON)
    old_data = models.JSONField('Eski Veri', null=True, blank=True)
    new_data = models.JSONField('Yeni Veri')
    
    # Açıklama
    reason = models.TextField('Gerekçe', blank=True, help_text='Değişiklik neden gerekli?')
    
    # Onay Durumu
    STATUS_CHOICES = [
        ('PENDING', 'Bekliyor'),
        ('APPROVED', 'Onaylandı'),
        ('REJECTED', 'Reddedildi'),
    ]
    status = models.CharField('Durum', max_length=10, default='PENDING', choices=STATUS_CHOICES)
    
    # Onay Bilgileri
    approved_by = models.ForeignKey(
        CustomUser,
        verbose_name='Onaylayan/Reddeden',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='approved_change_requests'  # ✅ DEĞİŞTİ
    )
    approved_at = models.DateTimeField('İşlem Tarihi', null=True, blank=True)
    rejection_reason = models.TextField('Red Nedeni', blank=True)
    
    # Admin Notu
    admin_note = models.TextField('Admin Notu', blank=True)
    
    # Tarihler
    created_at = models.DateTimeField('Oluşturulma', auto_now_add=True)
    updated_at = models.DateTimeField('Güncellenme', auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Değişiklik Talebi'
        verbose_name_plural = 'Değişiklik Talepleri'
    
    def __str__(self):
        status_icon = {
            'PENDING': '⏳',
            'APPROVED': '✅',
            'REJECTED': '❌'
        }.get(self.status, '?')
        
        return f"{status_icon} {self.get_change_type_display()} - {self.user.get_full_name()}"
    
    def is_pending(self):
        """Bekliyor mu?"""
        return self.status == 'PENDING'
    
    def is_approved(self):
        """Onaylandı mı?"""
        return self.status == 'APPROVED'
    
    def is_rejected(self):
        """Reddedildi mi?"""
        return self.status == 'REJECTED'
    
    def approve(self, approved_by_user, admin_note=''):
        """Talebi onayla ve değişikliği uygula"""
        from apps.schedule.models import Schedule
        
        self.status = 'APPROVED'
        self.approved_by = approved_by_user
        self.approved_at = timezone.now()
        self.admin_note = admin_note
        self.save()
        
        # Değişikliği uygula
        if self.change_type == 'CREATE':
            # Yeni ders oluştur
            Schedule.objects.create(
                **self.new_data,
                created_by=self.user
            )
        
        elif self.change_type == 'UPDATE' and self.schedule:
            # Dersi güncelle
            for field, value in self.new_data.items():
                setattr(self.schedule, field, value)
            self.schedule.save()
        
        elif self.change_type == 'DELETE' and self.schedule:
            # Dersi sil
            self.schedule.delete()
    
    def reject(self, rejected_by_user, reason=''):
        """Talebi reddet"""
        self.status = 'REJECTED'
        self.approved_by = rejected_by_user
        self.approved_at = timezone.now()
        self.rejection_reason = reason
        self.save()