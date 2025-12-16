"""
Schedule app admin
"""
from django.contrib import admin
from django.forms import Media
from django.utils.html import format_html
from django.urls import reverse
from django import forms
from .models import TimeSlot, Schedule


# Saat seçenekleri
START_TIME_CHOICES = [
    ('08:30', '08:30'),
    ('09:30', '09:30'),
    ('10:30', '10:30'),
    ('11:30', '11:30'),
    ('12:30', '12:30'),
    ('13:30', '13:30'),
    ('14:30', '14:30'),
    ('15:30', '15:30'),
    ('16:30', '16:30'),
    ('17:30', '17:30'),
    ('18:30', '18:30'),
    ('19:30', '19:30'),
    ('20:30', '20:30'),
    ('21:30', '21:30'),
    ('22:30', '22:30'),
]

END_TIME_CHOICES = [
    ('09:20', '09:20'),
    ('10:20', '10:20'),
    ('11:20', '11:20'),
    ('12:20', '12:20'),
    ('13:20', '13:20'),
    ('14:20', '14:20'),
    ('15:20', '15:20'),
    ('16:20', '16:20'),
    ('17:20', '17:20'),
    ('18:20', '18:20'),
    ('19:20', '19:20'),
    ('20:20', '20:20'),
    ('21:20', '21:20'),
    ('22:20', '22:20'),
    ('23:20', '23:20'),
]


class ScheduleAdminForm(forms.ModelForm):
    """Schedule için özel form - saat dropdownları"""
    
    start_time = forms.ChoiceField(
        choices=START_TIME_CHOICES,
        label='Başlama Saati',
        help_text='Dersin başlama saati'
    )
    
    end_time = forms.ChoiceField(
        choices=END_TIME_CHOICES,
        label='Bitiş Saati',
        help_text='Dersin bitiş saati'
    )
    
    class Meta:
        model = Schedule
        fields = '__all__'


class TimeSlotAdmin(admin.ModelAdmin):
    """Zaman Dilimi admin paneli - Sol menüde görünmez"""
    list_display = ['__str__', 'day', 'start_time', 'end_time', 'slot_order', 'is_active']
    list_filter = ['day', 'is_active']
    search_fields = []
    readonly_fields = ['created_at']
    ordering = ['slot_order', 'day', 'start_time']
    
    fieldsets = (
        ('Zaman Bilgileri', {
            'fields': ('day', 'start_time', 'end_time', 'slot_order')
        }),
        ('Durum', {
            'fields': ('is_active',)
        }),
        ('Tarih Bilgileri', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    """Ders Programı admin paneli"""
    
    form = ScheduleAdminForm  # Özel form kullan
    
    change_form_template = 'admin/schedule_change_form.html'
    add_form_template = 'admin/schedule_change_form.html'
    change_list_template = 'admin/schedule_changelist.html'
    
    list_display = ['get_course_code', 'get_course_name', 'get_section', 
                    'academic_unit', 'program', 'campus', 'building', 'classroom',
                    'day', 'start_time', 'end_time', 'academic_period', 'view_table_button']
    list_filter = ['academic_period', 'academic_unit', 'program', 
                   'campus', 'building', 'day']
    search_fields = ['course_section__course__code', 'course_section__course__name',
                     'classroom__name', 'course_section__instructor__first_name',
                     'course_section__instructor__last_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Akademik Program', {
            'fields': ('academic_unit', 'program', 'course_section', 'academic_period'),
            'description': 'Önce akademik birimi seçin, sonra program ve ders şubesi otomatik filtrelenecek'
        }),
        ('Zaman Bilgileri', {
            'fields': ('day', 'start_time', 'end_time'),
            'description': 'Başlama: 08:30-22:30, Bitiş: 09:20-23:20'
        }),
        ('Mekan Bilgisi', {
            'fields': ('campus', 'building', 'classroom'),
            'description': 'Önce kampüsü seçin, sonra bina ve derslik otomatik filtrelenecek'
        }),
        ('Sistem Bilgileri', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    class Media:
        css = {
            'all': ('https://cdn.jsdelivr.net/npm/select2@4.1.0-rc.0/dist/css/select2.min.css',)
        }
        js = (
            'https://cdn.jsdelivr.net/npm/select2@4.1.0-rc.0/dist/js/select2.min.js',
        )
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    def get_readonly_fields(self, request, obj=None):
        readonly = list(self.readonly_fields)
        if obj:
            readonly.append('created_by')
        return readonly
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'created_by':
            kwargs['initial'] = request.user
            kwargs['disabled'] = True
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
    
    def get_course_code(self, obj):
        return obj.course_section.course.code
    get_course_code.short_description = 'Ders Kodu'
    get_course_code.admin_order_field = 'course_section__course__code'
    
    def get_course_name(self, obj):
        return obj.course_section.course.name
    get_course_name.short_description = 'Ders Adı'
    get_course_name.admin_order_field = 'course_section__course__name'
    
    def get_section(self, obj):
        return obj.course_section.section_name
    get_section.short_description = 'Şube'
    
    def view_table_button(self, obj):
        """Her satırda Tablo Görünümü butonu"""
        url = reverse('schedule:table', args=[obj.program.id])
        return format_html(
            '<a class="button" href="{}?period={}" style="background-color: #417690; color: white; '
            'padding: 5px 10px; border-radius: 4px; text-decoration: none; font-size: 12px;">'
            '📅 Tablo Görünümü</a>',
            url,
            obj.academic_period.id
        )
    view_table_button.short_description = 'Aksiyon'
    
    def changelist_view(self, request, extra_context=None):
        """Liste görünümü için extra context ekle"""
        extra_context = extra_context or {}
        extra_context['program_list_url'] = reverse('schedule:program_list')
        return super().changelist_view(request, extra_context=extra_context)


# ============================================
# ❌ ProgramPermissionAdmin KALDIRILDI
# ============================================
# Kullanıcı Program İzinleri artık accounts.UserProgramPermission ile yönetiliyor
# Admin: /admin/accounts/userprogrampermission/