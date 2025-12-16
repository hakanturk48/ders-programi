"""
Accounts app admin
Kullanıcı yönetimi ve onay panelleri
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.utils import timezone
from django.urls import reverse
from django.shortcuts import redirect
from django.contrib import messages
from .models import CustomUser, UserProgramPermission, ChangeRequest


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """
    CustomUser admin paneli
    Email ile giriş, onay butonları
    """
    
    list_display = [
        'email', 'get_full_name', 'role', 'academic_unit', 
        'is_approved', 'is_active', 'created_at', 'approval_actions'
    ]
    
    list_filter = ['role', 'is_approved', 'is_active', 'academic_unit', 'created_at']
    
    search_fields = ['email', 'first_name', 'last_name', 'department']
    
    ordering = ['-created_at']
    
    readonly_fields = [
        'created_at', 'updated_at', 'last_login', 'last_login_ip',
        'approved_by', 'approved_at'
    ]
    
    fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('email', 'password', 'first_name', 'last_name', 'phone', 'title')
        }),
        ('Akademik Bilgiler', {
            'fields': ('academic_unit', 'department')
        }),
        ('Rol ve Onay', {
            'fields': ('role', 'is_approved', 'approved_by', 'approved_at', 'rejection_reason')
        }),
        ('Profil', {
            'fields': ('profile_photo', 'bio'),
            'classes': ('collapse',)
        }),
        ('İzinler', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        ('Tarihler', {
            'fields': ('created_at', 'updated_at', 'last_login', 'last_login_ip'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('email', 'password1', 'password2', 'first_name', 'last_name', 'phone')
        }),
        ('Akademik Bilgiler', {
            'fields': ('academic_unit', 'department', 'title')
        }),
        ('Rol ve İzinler', {
            'fields': ('role', 'is_approved', 'is_active', 'is_staff', 'is_superuser')
        }),
    )
    
    actions = ['approve_users', 'reject_users']
    
    def get_full_name(self, obj):
        """Tam ad"""
        return obj.get_full_name()
    get_full_name.short_description = 'Ad Soyad'
    
    def approval_actions(self, obj):
        """Onay/Red butonları"""
        if obj.is_approved:
            return format_html(
                '<span style="color: green;">✓ Onaylı</span> '
                '<a class="button" href="{}">İptal Et</a>',
                reverse('admin:accounts_customuser_unapprove', args=[obj.pk])
            )
        else:
            return format_html(
                '<a class="button" href="{}" style="background-color: #417690; color: white;">✓ Onayla</a> '
                '<a class="button" href="{}" style="background-color: #ba2121; color: white;">✗ Reddet</a>',
                reverse('admin:accounts_customuser_approve', args=[obj.pk]),
                reverse('admin:accounts_customuser_reject', args=[obj.pk])
            )
    approval_actions.short_description = 'İşlemler'
    approval_actions.allow_tags = True
    
    def approve_users(self, request, queryset):
        """Toplu onaylama"""
        count = 0
        for user in queryset:
            if not user.is_approved:
                user.is_approved = True
                user.approved_by = request.user
                user.approved_at = timezone.now()
                user.rejection_reason = ''
                user.save()
                count += 1
                
                # Email gönder (TODO: sonraki aşamada)
        
        self.message_user(request, f'{count} kullanıcı onaylandı.')
    approve_users.short_description = 'Seçili kullanıcıları onayla'
    
    def reject_users(self, request, queryset):
        """Toplu reddetme"""
        count = 0
        for user in queryset:
            if not user.is_approved:
                user.is_approved = False
                user.approved_by = request.user
                user.approved_at = timezone.now()
                user.rejection_reason = 'Toplu red işlemi'
                user.save()
                count += 1
                
                # Email gönder (TODO: sonraki aşamada)
        
        self.message_user(request, f'{count} kullanıcı reddedildi.', level=messages.WARNING)
    reject_users.short_description = 'Seçili kullanıcıları reddet'
    
    def get_urls(self):
        """Özel URL'ler ekle"""
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('<int:user_id>/approve/', self.admin_site.admin_view(self.approve_user_view), 
                 name='accounts_customuser_approve'),
            path('<int:user_id>/reject/', self.admin_site.admin_view(self.reject_user_view), 
                 name='accounts_customuser_reject'),
            path('<int:user_id>/unapprove/', self.admin_site.admin_view(self.unapprove_user_view), 
                 name='accounts_customuser_unapprove'),
        ]
        return custom_urls + urls
    
    def approve_user_view(self, request, user_id):
        """Tekil onaylama"""
        user = CustomUser.objects.get(pk=user_id)
        user.is_approved = True
        user.approved_by = request.user
        user.approved_at = timezone.now()
        user.rejection_reason = ''
        user.save()
        
        messages.success(request, f'{user.get_full_name()} onaylandı.')
        # Email gönder (TODO)
        
        return redirect('admin:accounts_customuser_changelist')
    
    def reject_user_view(self, request, user_id):
        """Tekil reddetme"""
        user = CustomUser.objects.get(pk=user_id)
        user.is_approved = False
        user.approved_by = request.user
        user.approved_at = timezone.now()
        user.rejection_reason = 'Admin tarafından reddedildi'
        user.save()
        
        messages.warning(request, f'{user.get_full_name()} reddedildi.')
        # Email gönder (TODO)
        
        return redirect('admin:accounts_customuser_changelist')
    
    def unapprove_user_view(self, request, user_id):
        """Onayı iptal et"""
        user = CustomUser.objects.get(pk=user_id)
        user.is_approved = False
        user.approved_by = None
        user.approved_at = None
        user.save()
        
        messages.info(request, f'{user.get_full_name()} onayı iptal edildi.')
        
        return redirect('admin:accounts_customuser_changelist')


@admin.register(UserProgramPermission)
class UserProgramPermissionAdmin(admin.ModelAdmin):
    """
    Kullanıcı-Program İzin yönetimi
    """
    
    list_display = [
        'user', 'program', 'can_view', 'can_edit', 'can_delete',
        'is_approved', 'requested_at', 'permission_actions'
    ]
    
    list_filter = ['is_approved', 'can_edit', 'requested_at', 'program__academic_unit']
    
    search_fields = [
        'user__email', 'user__first_name', 'user__last_name',
        'program__name', 'program__code'
    ]
    
    readonly_fields = ['requested_at', 'approved_by', 'approved_at']
    
    fieldsets = (
        ('Kullanıcı ve Program', {
            'fields': ('user', 'program')
        }),
        ('İzinler', {
            'fields': ('can_view', 'can_edit', 'can_delete')
        }),
        ('Onay Bilgileri', {
            'fields': ('is_approved', 'approved_by', 'approved_at', 'rejection_reason')
        }),
        ('Tarihler', {
            'fields': ('requested_at',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_permissions', 'reject_permissions']
    
    def permission_actions(self, obj):
        """Onay/Red butonları"""
        if obj.is_approved:
            return format_html(
                '<span style="color: green;">✓ Onaylı</span>'
            )
        else:
            return format_html(
                '<a class="button" href="{}" style="background-color: #417690; color: white;">✓ Onayla</a> '
                '<a class="button" href="{}" style="background-color: #ba2121; color: white;">✗ Reddet</a>',
                reverse('admin:accounts_userprogrampermission_approve', args=[obj.pk]),
                reverse('admin:accounts_userprogrampermission_reject', args=[obj.pk])
            )
    permission_actions.short_description = 'İşlemler'
    permission_actions.allow_tags = True
    
    def approve_permissions(self, request, queryset):
        """Toplu onaylama"""
        count = 0
        for permission in queryset:
            if not permission.is_approved:
                permission.approve(request.user)
                count += 1
                # Email gönder (TODO)
        
        self.message_user(request, f'{count} izin onaylandı.')
    approve_permissions.short_description = 'Seçili izinleri onayla'
    
    def reject_permissions(self, request, queryset):
        """Toplu reddetme"""
        count = 0
        for permission in queryset:
            if not permission.is_approved:
                permission.reject(request.user, 'Toplu red işlemi')
                count += 1
                # Email gönder (TODO)
        
        self.message_user(request, f'{count} izin reddedildi.', level=messages.WARNING)
    reject_permissions.short_description = 'Seçili izinleri reddet'
    
    def get_urls(self):
        """Özel URL'ler ekle"""
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('<int:permission_id>/approve/', self.admin_site.admin_view(self.approve_permission_view), 
                 name='accounts_userprogrampermission_approve'),
            path('<int:permission_id>/reject/', self.admin_site.admin_view(self.reject_permission_view), 
                 name='accounts_userprogrampermission_reject'),
        ]
        return custom_urls + urls
    
    def approve_permission_view(self, request, permission_id):
        """Tekil onaylama"""
        permission = UserProgramPermission.objects.get(pk=permission_id)
        permission.approve(request.user)
        
        messages.success(request, f'{permission.user.get_full_name()} → {permission.program.name} izni onaylandı.')
        # Email gönder (TODO)
        
        return redirect('admin:accounts_userprogrampermission_changelist')
    
    def reject_permission_view(self, request, permission_id):
        """Tekil reddetme"""
        permission = UserProgramPermission.objects.get(pk=permission_id)
        permission.reject(request.user, 'Admin tarafından reddedildi')
        
        messages.warning(request, f'{permission.user.get_full_name()} → {permission.program.name} izni reddedildi.')
        # Email gönder (TODO)
        
        return redirect('admin:accounts_userprogrampermission_changelist')


@admin.register(ChangeRequest)
class ChangeRequestAdmin(admin.ModelAdmin):
    """
    Değişiklik Talepleri yönetimi
    """
    
    list_display = [
        'get_status_icon', 'user', 'program', 'change_type',
        'created_at', 'status', 'change_actions'
    ]
    
    list_filter = ['status', 'change_type', 'created_at', 'program']
    
    search_fields = [
        'user__email', 'user__first_name', 'user__last_name',
        'program__name', 'reason'
    ]
    
    readonly_fields = ['created_at', 'updated_at', 'approved_by', 'approved_at']
    
    fieldsets = (
        ('Talep Bilgileri', {
            'fields': ('user', 'program', 'change_type', 'schedule')
        }),
        ('Değişiklik Detayları', {
            'fields': ('old_data', 'new_data', 'reason'),
            'classes': ('wide',)
        }),
        ('Onay Durumu', {
            'fields': ('status', 'approved_by', 'approved_at', 'rejection_reason', 'admin_note')
        }),
        ('Tarihler', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_changes', 'reject_changes']
    
    def get_status_icon(self, obj):
        """Durum ikonu"""
        icons = {
            'PENDING': '⏳',
            'APPROVED': '✅',
            'REJECTED': '❌'
        }
        return icons.get(obj.status, '?')
    get_status_icon.short_description = ''
    
    def change_actions(self, obj):
        """Onay/Red butonları"""
        if obj.is_pending():
            return format_html(
                '<a class="button" href="{}" style="background-color: #417690; color: white;">✓ Onayla</a> '
                '<a class="button" href="{}" style="background-color: #ba2121; color: white;">✗ Reddet</a>',
                reverse('admin:accounts_changerequest_approve', args=[obj.pk]),
                reverse('admin:accounts_changerequest_reject', args=[obj.pk])
            )
        else:
            return obj.get_status_display()
    change_actions.short_description = 'İşlemler'
    change_actions.allow_tags = True
    
    def approve_changes(self, request, queryset):
        """Toplu onaylama"""
        count = 0
        for change in queryset.filter(status='PENDING'):
            try:
                change.approve(request.user)
                count += 1
                # Email gönder (TODO)
            except Exception as e:
                messages.error(request, f'{change}: Hata - {str(e)}')
        
        if count > 0:
            self.message_user(request, f'{count} değişiklik onaylandı ve uygulandı.')
    approve_changes.short_description = 'Seçili değişiklikleri onayla'
    
    def reject_changes(self, request, queryset):
        """Toplu reddetme"""
        count = 0
        for change in queryset.filter(status='PENDING'):
            change.reject(request.user, 'Toplu red işlemi')
            count += 1
            # Email gönder (TODO)
        
        self.message_user(request, f'{count} değişiklik reddedildi.', level=messages.WARNING)
    reject_changes.short_description = 'Seçili değişiklikleri reddet'
    
    def get_urls(self):
        """Özel URL'ler ekle"""
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('<int:change_id>/approve/', self.admin_site.admin_view(self.approve_change_view), 
                 name='accounts_changerequest_approve'),
            path('<int:change_id>/reject/', self.admin_site.admin_view(self.reject_change_view), 
                 name='accounts_changerequest_reject'),
        ]
        return custom_urls + urls
    
    def approve_change_view(self, request, change_id):
        """Tekil onaylama"""
        change = ChangeRequest.objects.get(pk=change_id)
        
        try:
            change.approve(request.user)
            messages.success(request, f'Değişiklik onaylandı ve uygulandı: {change.get_change_type_display()}')
            # Email gönder (TODO)
        except Exception as e:
            messages.error(request, f'Hata: {str(e)}')
        
        return redirect('admin:accounts_changerequest_changelist')
    
    def reject_change_view(self, request, change_id):
        """Tekil reddetme"""
        change = ChangeRequest.objects.get(pk=change_id)
        change.reject(request.user, 'Admin tarafından reddedildi')
        
        messages.warning(request, f'Değişiklik reddedildi: {change.get_change_type_display()}')
        # Email gönder (TODO)
        
        return redirect('admin:accounts_changerequest_changelist')