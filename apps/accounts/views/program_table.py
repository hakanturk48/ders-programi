"""
Program Table View - Kullanıcı İçin (Yetki Kontrollü)
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from apps.academic.models import Program
from apps.courses.models import AcademicPeriod
from apps.schedule.models import Schedule
from apps.schedule.utils.schedule_generator import generate_schedule_table, get_days, get_time_slots


@login_required
def user_program_table_view(request, program_id):
    """
    Kullanıcının yetki sahibi olduğu program için tablo görünümü
    
    YETKİ KONTROLLARI:
    1. Kullanıcı bu programa erişim iznine sahip mi?
    2. İzin onaylı mı?
    """
    program = get_object_or_404(Program, id=program_id)
    
    # ✅ YETKİ KONTROLÜ
    if not request.user.can_edit_program(program):
        messages.error(
            request,
            f'"{program.name}" programına erişim yetkiniz bulunmuyor. '
            'Lütfen admin ile iletişime geçin.'
        )
        return redirect('accounts:dashboard')
    
    # Akademik dönem filtresi
    period_id = request.GET.get('period')
    if period_id:
        academic_period = get_object_or_404(AcademicPeriod, id=period_id)
    else:
        # Varsayılan olarak aktif dönemi al
        academic_period = AcademicPeriod.objects.filter(is_current=True).first()
        
        # Aktif dönem yoksa ilk dönemi al
        if not academic_period:
            academic_period = AcademicPeriod.objects.first()
    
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
    
    # Kullanıcının bu programdaki izinlerini getir
    from apps.accounts.models import UserProgramPermission
    user_permission = UserProgramPermission.objects.filter(
        user=request.user,
        program=program,
        is_approved=True
    ).first()
    
    context = {
        'program': program,
        'academic_period': academic_period,
        'academic_periods': academic_periods,
        'table_data': table_data,
        'days': get_days(),
        'time_slots': get_time_slots(),
        'class_levels': [1, 2, 3, 4],
        'user_permission': user_permission,  # Template'de yetki kontrolü için
        'is_user_view': True,  # Bu kullanıcı görünümü (admin değil)
    }
    
    return render(request, 'schedule/table/schedule_table.html', context)