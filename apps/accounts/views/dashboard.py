"""
Dashboard views
Kullanıcı ana sayfası
"""
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from apps.accounts.models import UserProgramPermission


@login_required
def dashboard_view(request):
    """
    Kullanıcı dashboard'u
    Role göre farklı içerik gösterilecek
    """
    user = request.user
    
    # Program Sorumlusu için onaylı programları getir
    user_programs = None
    if user.is_program_sorumlusu():
        user_programs = UserProgramPermission.objects.filter(
            user=user,
            is_approved=True
        ).select_related('program', 'program__academic_unit')
    
    context = {
        'page_title': 'Ana Sayfa',
        'user': user,
        'user_programs': user_programs,
    }
    
    # Role göre template seç
    if user.is_admin_role():
        template = 'accounts/dashboard_admin.html'
    elif user.is_program_sorumlusu():
        template = 'accounts/dashboard_program_sorumlusu.html'
    else:
        template = 'accounts/dashboard_goruntuleyici.html'
    
    return render(request, template, context)