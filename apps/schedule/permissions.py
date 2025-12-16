"""
Schedule app permissions
"""
from rest_framework import permissions
from .models import ProgramPermission


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Admin her şeyi yapabilir, diğerleri sadece okuyabilir
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff


class CanEditProgram(permissions.BasePermission):
    """
    Kullanıcı bu programı düzenleyebilir mi?
    """
    def has_permission(self, request, view):
        # Admin her şeyi yapabilir
        if request.user and request.user.is_staff:
            return True
        
        # Program ID'yi al (URL veya body'den)
        program_id = view.kwargs.get('program_id') or request.data.get('program')
        
        if not program_id:
            return False
        
        # Kullanıcının bu program için izni var mı?
        return ProgramPermission.objects.filter(
            user=request.user,
            program_id=program_id,
            can_edit=True,
            is_active=True
        ).exists()
    
    def has_object_permission(self, request, view, obj):
        # Admin her şeyi yapabilir
        if request.user and request.user.is_staff:
            return True
        
        # Schedule objesinin programını kontrol et
        program = obj.program
        
        return ProgramPermission.objects.filter(
            user=request.user,
            program=program,
            can_edit=True,
            is_active=True
        ).exists()