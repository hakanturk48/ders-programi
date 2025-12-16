"""
Ders programı tablo görünümleri
"""
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from apps.academic.models import Program
from apps.courses.models import AcademicPeriod
from ..models import Schedule
from ..utils.schedule_generator import generate_schedule_table, get_days, get_time_slots


@login_required
def schedule_table_view(request, program_id):
    """
    Program için haftalık ders programı tablosu
    """
    program = get_object_or_404(Program, id=program_id)
    
    # Akademik dönem filtresi
    period_id = request.GET.get('period')
    if period_id:
        academic_period = get_object_or_404(AcademicPeriod, id=period_id)
    else:
        # Varsayılan olarak aktif dönemi al
        academic_period = AcademicPeriod.objects.filter(is_current=True).first()
    
    # Ders programlarını çek
    schedules = Schedule.objects.filter(
        program=program,
        academic_period=academic_period
    ).select_related(
        'course_section__course',
        'course_section__instructor',
        'classroom',
        'building',
        'campus'
    ).prefetch_related(
        'course_section__course__program'
    )
    
    # Tablo oluştur
    table_data = generate_schedule_table(schedules, program)
    
    # Tüm akademik dönemler (filtreleme için)
    academic_periods = AcademicPeriod.objects.all().order_by('-year', '-semester')
    
    context = {
        'program': program,
        'academic_period': academic_period,
        'academic_periods': academic_periods,
        'table_data': table_data,
        'days': get_days(),
        'time_slots': get_time_slots(),
        'class_levels': [1, 2, 3, 4],
    }
    
    return render(request, 'schedule/table/schedule_table.html', context)


@login_required
def program_list_view(request):
    """
    Kullanıcının erişebileceği programları listele
    """
    if request.user.is_staff:
        # Admin tüm programları görebilir
        programs = Program.objects.all()
    else:
        # Normal kullanıcı sadece izinli programları görebilir
        from apps.accounts.models import UserProgramPermission
        permissions = UserProgramPermission.objects.filter(
            user=request.user,
            is_approved=True
        ).select_related('program')
        programs = [p.program for p in permissions]
    
    context = {
        'programs': programs,
    }
    
    return render(request, 'schedule/program_list.html', context)