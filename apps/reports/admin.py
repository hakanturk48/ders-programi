"""
Reports app admin
"""
from django.contrib import admin
from django.shortcuts import redirect
from .models import ClassroomAvailability


@admin.register(ClassroomAvailability)
class ClassroomAvailabilityAdmin(admin.ModelAdmin):
    """
    Boş Derslik Arama
    Admin panelinde link gösterir, tıklandığında boş derslik sayfasına yönlendirir
    """
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_module_permission(self, request):
        return True
    
    def changelist_view(self, request, extra_context=None):
        """Liste görünümü yerine boş derslik arama sayfasına yönlendir"""
        return redirect('reports:classroom_availability')