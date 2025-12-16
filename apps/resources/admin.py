"""
Resources app admin
Admin paneline kaynak modellerini kaydetme
"""
from django.contrib import admin
from .models import Building, Classroom, Instructor


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    """Bina admin paneli"""
    list_display = ['name', 'code', 'campus', 'is_active', 'created_at']
    list_filter = ['campus', 'is_active']
    search_fields = ['name', 'code']  # Arama için gerekli
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('name', 'code', 'campus')
        }),
        ('Durum', {
            'fields': ('is_active',)
        }),
        ('Tarih Bilgileri', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    """Derslik admin paneli"""
    list_display = ['name', 'code', 'room_type', 'capacity', 'campus', 
                    'building', 'floor', 'is_active']
    list_filter = ['room_type', 'campus', 'building', 'is_active']
    search_fields = ['name', 'code']
    readonly_fields = ['created_at', 'updated_at']
    # autocomplete_fields kaldırıldı - ChainedForeignKey kullanıyoruz
    
    fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('name', 'code', 'room_type', 'capacity')
        }),
        ('Konum Bilgileri', {
            'fields': ('campus', 'building', 'floor')
        }),
        ('Durum', {
            'fields': ('is_active',)
        }),
        ('Tarih Bilgileri', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Instructor)
class InstructorAdmin(admin.ModelAdmin):
    """Öğretim Elemanı admin paneli"""
    list_display = ['get_full_name_with_title', 'academic_unit', 'program',
                    'email', 'phone', 'is_active']
    list_filter = ['title', 'academic_unit', 'program', 'is_active']
    search_fields = ['first_name', 'last_name', 'email']
    readonly_fields = ['created_at', 'updated_at']
    # autocomplete_fields kaldırıldı - ChainedForeignKey kullanıyoruz
    
    fieldsets = (
        ('Kişisel Bilgiler', {
            'fields': ('title', 'first_name', 'last_name')
        }),
        ('Akademik Bilgiler', {
            'fields': ('academic_unit', 'program')
        }),
        ('İletişim Bilgileri', {
            'fields': ('email', 'phone')
        }),
        ('Durum', {
            'fields': ('is_active',)
        }),
        ('Tarih Bilgileri', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_full_name_with_title(self, obj):
        """Unvanlı tam ad"""
        return str(obj)
    get_full_name_with_title.short_description = 'Öğretim Elemanı'