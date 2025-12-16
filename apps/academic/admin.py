"""
Academic app admin
Admin paneline akademik modelleri kaydetme
"""
from django.contrib import admin
from .models import Campus, AcademicUnit, Program


@admin.register(Campus)
class CampusAdmin(admin.ModelAdmin):
    """Kampüs admin paneli"""
    list_display = ['name', 'code', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'code', 'address']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('name', 'code', 'address')
        }),
        ('Durum', {
            'fields': ('is_active',)
        }),
        ('Tarih Bilgileri', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)  # Varsayılan olarak kapalı
        }),
    )


@admin.register(AcademicUnit)
class AcademicUnitAdmin(admin.ModelAdmin):
    """Akademik Birim admin paneli"""
    list_display = ['name', 'code', 'unit_type', 'campus', 'is_active', 'created_at']
    list_filter = ['unit_type', 'campus', 'is_active', 'created_at']
    search_fields = ['name', 'code']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('name', 'code', 'unit_type', 'campus')
        }),
        ('Durum', {
            'fields': ('is_active',)
        }),
        ('Tarih Bilgileri', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    """Program admin paneli"""
    list_display = ['name', 'code', 'program_type', 'education_type', 
                    'academic_unit', 'total_semesters', 'is_active', 'created_at']
    list_filter = ['program_type', 'education_type', 'academic_unit', 
                   'total_semesters', 'is_active', 'created_at']
    search_fields = ['name', 'code']  # Autocomplete için arama
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('name', 'code', 'academic_unit')
        }),
        ('Program Özellikleri', {
            'fields': ('program_type', 'education_type', 'total_semesters')
        }),
        ('Durum', {
            'fields': ('is_active',)
        }),
        ('Tarih Bilgileri', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )