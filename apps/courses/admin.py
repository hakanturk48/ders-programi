"""
Courses app admin
"""
from django.contrib import admin
from .models import AcademicPeriod, Course, CourseSection, SectionDefinition


# ============================================
# YENİ ADMIN - ŞUBE TANIMLARI ✨
# ============================================

@admin.register(SectionDefinition)
class SectionDefinitionAdmin(admin.ModelAdmin):
    """
    Şube Tanımları Admin
    """
    list_display = ['name', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']
    list_editable = ['order', 'is_active']
    ordering = ['order', 'name']
    
    fieldsets = (
        ('Şube Bilgisi', {
            'fields': ('name', 'order', 'is_active'),
            'description': 'Şube adlarını A, A1, A2, B, B1 şeklinde tanımlayın.'
        }),
        ('Tarih Bilgileri', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    # Toplu işlemler
    actions = ['activate_sections', 'deactivate_sections']
    
    def activate_sections(self, request, queryset):
        """Seçili şubeleri aktif et"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'✅ {updated} şube aktif edildi.')
    activate_sections.short_description = '✅ Seçili şubeleri aktif et'
    
    def deactivate_sections(self, request, queryset):
        """Seçili şubeleri pasif et"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'❌ {updated} şube pasif edildi.')
    deactivate_sections.short_description = '❌ Seçili şubeleri pasif et'


# ============================================
# MEVCUT ADMIN'LER (GÜNCELLENMIŞ)
# ============================================

@admin.register(AcademicPeriod)
class AcademicPeriodAdmin(admin.ModelAdmin):
    """Akademik Dönem admin paneli"""
    list_display = ['__str__', 'start_date', 'end_date', 'is_current', 'created_at']
    list_filter = ['semester', 'is_current', 'year']
    search_fields = ['year']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Dönem Bilgileri', {
            'fields': ('year', 'semester', 'start_date', 'end_date')
        }),
        ('Durum', {
            'fields': ('is_current',)
        }),
        ('Tarih Bilgileri', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class CourseSectionInline(admin.TabularInline):
    """Ders şubelerini inline olarak göster"""
    model = CourseSection
    extra = 1
    fields = ['section_name', 'instructor', 'quota', 'academic_period', 
              'reset_load', 'is_online', 'is_active']
    autocomplete_fields = ['instructor']
    # section_name artık ForeignKey - otomatik dropdown olacak ✨
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Akademik dönem için sadece aktif dönemleri göster"""
        if db_field.name == "academic_period":
            kwargs["queryset"] = AcademicPeriod.objects.filter(is_current=True)
        # Şube için sadece aktif şubeleri göster ✨
        elif db_field.name == "section_name":
            kwargs["queryset"] = SectionDefinition.objects.filter(is_active=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Ders admin paneli - Şube bilgileri ile birlikte"""
    
    change_list_template = "courses/course_changelist.html"
    
    # Şube bilgileri de dahil edilmiş liste
    list_display = [
        'code', 'name', 'get_section_name', 'get_instructor',
        'program', 'semester', 'theory_hours', 'practice_hours', 
        'credit', 'ects', 'course_type',
        'get_quota', 'get_academic_period', 
        'get_reset_load', 'get_is_online', 'is_active'
    ]
    list_filter = ['program', 'semester', 'course_type', 'is_active']
    search_fields = ['code', 'name']
    autocomplete_fields = ['program']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [CourseSectionInline]
    
    fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('code', 'name', 'program', 'semester')
        }),
        ('Ders Detayları', {
            'fields': ('theory_hours', 'practice_hours', 'credit', 'ects', 'course_type')
        }),
        ('Durum', {
            'fields': ('is_active',)
        }),
        ('Tarih Bilgileri', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_section_name(self, obj):
        """İlk şubenin adı"""
        section = CourseSection.objects.filter(course=obj).first()
        # DEĞİŞTİRİLDİ: .name ekle (ForeignKey) ✨
        return section.section_name.name if section else '-'
    get_section_name.short_description = 'ŞUBE'
    
    def get_instructor(self, obj):
        """İlk şubenin öğretim elemanı"""
        section = CourseSection.objects.filter(course=obj).select_related('instructor').first()
        if section and section.instructor:
            return f"{section.instructor.get_title_display()} {section.instructor.first_name} {section.instructor.last_name}"
        return '-'
    get_instructor.short_description = 'ÖĞRETİM ELEMANI'
    
    def get_quota(self, obj):
        """İlk şubenin kontenjanı"""
        section = CourseSection.objects.filter(course=obj).first()
        return section.quota if section else '-'
    get_quota.short_description = 'KONTENJAN'
    
    def get_academic_period(self, obj):
        """İlk şubenin akademik dönemi"""
        section = CourseSection.objects.filter(course=obj).select_related('academic_period').first()
        return section.academic_period if section else '-'
    get_academic_period.short_description = 'AKADEMİK DÖNEM'
    
    def get_reset_load(self, obj):
        """İlk şubenin ders yükü sıfırlanacak mı bilgisi"""
        section = CourseSection.objects.filter(course=obj).first()
        if section:
            return section.reset_load
        return None
    get_reset_load.short_description = 'DERS YÜKÜ SIFIRLANACAK MI?'
    get_reset_load.boolean = True
    
    def get_is_online(self, obj):
        """İlk şubenin uzaktan eğitim mi bilgisi"""
        section = CourseSection.objects.filter(course=obj).first()
        if section:
            return section.is_online
        return None
    get_is_online.short_description = 'UZAKTAN EĞİTİM Mİ?'
    get_is_online.boolean = True


@admin.register(CourseSection)
class CourseSectionAdmin(admin.ModelAdmin):
    """Ders Şubesi admin paneli - Her şube ayrı satırda"""
    list_display = ['get_course_code', 'get_course_name', 'get_section_name',  # DEĞİŞTİ ✨
                    'instructor', 'get_theory_hours', 'get_practice_hours',
                    'get_credit', 'get_ects', 'get_course_type',
                    'quota', 'reset_load', 'is_online', 'is_active']
    list_filter = ['academic_period', 'course__program', 'course__course_type',
                   'section_name', 'reset_load', 'is_online', 'is_active']  # section_name filtreleme ✨
    search_fields = ['course__code', 'course__name', 'section_name__name',  # DEĞİŞTİ ✨
                     'instructor__first_name', 'instructor__last_name']
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['course', 'instructor']
    
    fieldsets = (
        ('Şube Bilgileri', {
            'fields': ('course', 'section_name', 'academic_period')  # section_name dropdown olacak ✨
        }),
        ('Öğretim Elemanı ve Kontenjan', {
            'fields': ('instructor', 'quota')
        }),
        ('Ders Özellikleri', {
            'fields': ('reset_load', 'is_online')
        }),
        ('Durum', {
            'fields': ('is_active',)
        }),
        ('Tarih Bilgileri', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Akademik dönem ve şube için sadece aktif olanları göster"""
        if db_field.name == "academic_period":
            kwargs["queryset"] = AcademicPeriod.objects.filter(is_current=True)
        # Şube için sadece aktif şubeleri göster ✨
        elif db_field.name == "section_name":
            kwargs["queryset"] = SectionDefinition.objects.filter(is_active=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
    
    def get_course_code(self, obj):
        return obj.course.code
    get_course_code.short_description = 'Ders Kodu'
    get_course_code.admin_order_field = 'course__code'
    
    def get_course_name(self, obj):
        return obj.course.name
    get_course_name.short_description = 'Ders Adı'
    get_course_name.admin_order_field = 'course__name'
    
    # DEĞİŞTİRİLDİ: .name ekle (ForeignKey) ✨
    def get_section_name(self, obj):
        return obj.section_name.name
    get_section_name.short_description = 'Şube'
    get_section_name.admin_order_field = 'section_name__name'
    
    def get_theory_hours(self, obj):
        return obj.course.theory_hours
    get_theory_hours.short_description = 'T'
    get_theory_hours.admin_order_field = 'course__theory_hours'
    
    def get_practice_hours(self, obj):
        return obj.course.practice_hours
    get_practice_hours.short_description = 'U'
    get_practice_hours.admin_order_field = 'course__practice_hours'
    
    def get_credit(self, obj):
        return obj.course.credit
    get_credit.short_description = 'Kredi'
    get_credit.admin_order_field = 'course__credit'
    
    def get_ects(self, obj):
        return obj.course.ects
    get_ects.short_description = 'AKTS'
    get_ects.admin_order_field = 'course__ects'
    
    def get_course_type(self, obj):
        return obj.course.get_course_type_display()
    get_course_type.short_description = 'Ders Türü'
    get_course_type.admin_order_field = 'course__course_type'