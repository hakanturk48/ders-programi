from django.shortcuts import render
"""
Academic app views
API endpoints for AJAX requests
"""
from django.http import JsonResponse
from .models import Program


def programs_by_unit_api(request, unit_id):
    """
    AJAX: Akademik birime göre programları döndür
    """
    programs = Program.objects.filter(
        academic_unit_id=unit_id
    ).values('id', 'name', 'code').order_by('name')
    
    return JsonResponse({
        'programs': list(programs)
    })
# Create your views here.
