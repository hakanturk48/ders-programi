"""
Schedule List View - Kullanıcı İçin
Admin panelindeki ders programı listesi gibi
"""
import json
from django.core.serializers.json import DjangoJSONEncoder
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from apps.academic.models import Program, Campus, AcademicUnit
from apps.courses.models import AcademicPeriod, CourseSection
from apps.schedule.models import Schedule
from apps.resources.models import Building, Classroom


# Sabit saat listeleri (admin.py'deki ile aynı)
START_TIME_CHOICES = [
    '08:30', '09:30', '10:30', '11:30', '12:30', '13:30', '14:30',
    '15:30', '16:30', '17:30', '18:30', '19:30', '20:30', '21:30', '22:30'
]

END_TIME_CHOICES = [
    '09:20', '10:20', '11:20', '12:20', '13:20', '14:20', '15:20',
    '16:20', '17:20', '18:20', '19:20', '20:20', '21:20', '22:20', '23:20'
]


@login_required
def schedule_list_view(request, program_id):
    """
    Programın ders programlarını listele
    Kullanıcı sadece yetkili olduğu programı görebilir
    """
    program = get_object_or_404(Program, id=program_id)
    
    # YETKİ KONTROLÜ
    if not request.user.can_edit_program(program):
        messages.error(request, f'"{program.name}" programına erişim yetkiniz bulunmuyor.')
        return redirect('accounts:dashboard')
    
    # Filtreler
    period_id = request.GET.get('period')
    day = request.GET.get('day')
    
    # Ders programlarını çek
    schedules = Schedule.objects.filter(program=program)
    
    # Akademik dönem filtresi
    if period_id:
        schedules = schedules.filter(academic_period_id=period_id)
    else:
        # Varsayılan: aktif dönem
        active_period = AcademicPeriod.objects.filter(is_current=True).first()
        if active_period:
            schedules = schedules.filter(academic_period=active_period)
    
    # Gün filtresi
    if day:
        schedules = schedules.filter(day=day)
    
    # Select related ile optimize et
    schedules = schedules.select_related(
        'course_section__course',
        'course_section__instructor',
        'classroom',
        'building',
        'campus',
        'academic_period'
    ).order_by('day', 'start_time')
    
    # Filtre seçenekleri
    academic_periods = AcademicPeriod.objects.all().order_by('-year', '-semester')
    days = Schedule.DAY_CHOICES
    
    # Kullanıcı izinleri
    from apps.accounts.models import UserProgramPermission
    user_permission = UserProgramPermission.objects.filter(
        user=request.user,
        program=program,
        is_approved=True
    ).first()
    
    context = {
        'program': program,
        'schedules': schedules,
        'academic_periods': academic_periods,
        'days': days,
        'selected_period': period_id,
        'selected_day': day,
        'user_permission': user_permission,
        'total_count': schedules.count(),
    }
    
    return render(request, 'accounts/schedule_list.html', context)


@login_required
def schedule_create_view(request, program_id):
    """
    Yeni ders programı ekleme sayfası
    """
    program = get_object_or_404(Program, id=program_id)
    
    # YETKİ KONTROLÜ
    if not request.user.can_edit_program(program):
        messages.error(request, f'"{program.name}" programına erişim yetkiniz bulunmuyor.')
        return redirect('accounts:dashboard')
    
    # POST: Form gönderildi
    if request.method == 'POST':
        try:
            # Form verilerini al
            course_section_id = request.POST.get('course_section')
            academic_period_id = request.POST.get('academic_period')
            day = request.POST.get('day')
            start_time = request.POST.get('start_time')
            end_time = request.POST.get('end_time')
            campus_id = request.POST.get('campus')
            building_id = request.POST.get('building')
            classroom_id = request.POST.get('classroom')
            
            # Objeleri çek
            course_section = CourseSection.objects.get(id=course_section_id)
            academic_period = AcademicPeriod.objects.get(id=academic_period_id)
            campus = Campus.objects.get(id=campus_id)
            building = Building.objects.get(id=building_id)
            classroom = Classroom.objects.get(id=classroom_id)
            
            # Schedule oluştur
            schedule = Schedule.objects.create(
                academic_unit=program.academic_unit,
                program=program,
                course_section=course_section,
                academic_period=academic_period,
                day=day,
                start_time=start_time,
                end_time=end_time,
                campus=campus,
                building=building,
                classroom=classroom,
                created_by=request.user
            )
            
            messages.success(request, f'✅ Ders programı başarıyla eklendi: {course_section.course.code}')
            return redirect('accounts:schedule_list', program_id=program.id)
            
        except Exception as e:
            messages.error(request, f'❌ Hata: {str(e)}')
    
    # GET: Formu göster
    academic_periods = AcademicPeriod.objects.filter(
        is_current=True
    ).order_by('-year', '-semester')
    
    campuses = Campus.objects.filter(is_active=True).order_by('name')
    
    course_sections = CourseSection.objects.filter(
        course__program=program,
        is_active=True
    ).select_related(
        'course',
        'instructor',
        'section_name',
        'academic_period'
    ).order_by('course__code', 'section_name__name')
    
    buildings = Building.objects.filter(
        is_active=True
    ).values('id', 'name', 'campus_id')
    
    classrooms = Classroom.objects.filter(
        is_active=True
    ).values('id', 'name', 'building_id', 'capacity')
    
    context = {
        'program': program,
        'is_create': True,
        'schedule': None,  # Boş schedule objesi
        'academic_periods': academic_periods,
        'campuses': campuses,
        'course_sections': course_sections,
        'start_times': START_TIME_CHOICES,
        'end_times': END_TIME_CHOICES,
        'buildings': json.dumps(list(buildings), cls=DjangoJSONEncoder),
        'classrooms': json.dumps(list(classrooms), cls=DjangoJSONEncoder),
    }
    
    return render(request, 'accounts/schedule_form.html', context)


@login_required
def schedule_edit_view(request, program_id, schedule_id):
    """
    Ders programı düzenleme sayfası
    """
    program = get_object_or_404(Program, id=program_id)
    schedule = get_object_or_404(Schedule, id=schedule_id, program=program)
    
    # YETKİ KONTROLÜ
    if not request.user.can_edit_program(program):
        messages.error(request, f'"{program.name}" programına erişim yetkiniz bulunmuyor.')
        return redirect('accounts:dashboard')
    
    # POST: Form gönderildi
    if request.method == 'POST':
        try:
            # Form verilerini al
            course_section_id = request.POST.get('course_section')
            academic_period_id = request.POST.get('academic_period')
            day = request.POST.get('day')
            start_time = request.POST.get('start_time')
            end_time = request.POST.get('end_time')
            campus_id = request.POST.get('campus')
            building_id = request.POST.get('building')
            classroom_id = request.POST.get('classroom')
            
            # Objeleri çek
            course_section = CourseSection.objects.get(id=course_section_id)
            academic_period = AcademicPeriod.objects.get(id=academic_period_id)
            campus = Campus.objects.get(id=campus_id)
            building = Building.objects.get(id=building_id)
            classroom = Classroom.objects.get(id=classroom_id)
            
            # Schedule güncelle
            schedule.course_section = course_section
            schedule.academic_period = academic_period
            schedule.day = day
            schedule.start_time = start_time
            schedule.end_time = end_time
            schedule.campus = campus
            schedule.building = building
            schedule.classroom = classroom
            schedule.save()
            
            messages.success(request, f'✅ Ders programı başarıyla güncellendi: {course_section.course.code}')
            return redirect('accounts:schedule_list', program_id=program.id)
            
        except Exception as e:
            messages.error(request, f'❌ Hata: {str(e)}')
    
    # GET: Formu göster
    academic_periods = AcademicPeriod.objects.filter(
        is_current=True
    ).order_by('-year', '-semester')
    
    campuses = Campus.objects.filter(is_active=True).order_by('name')
    
    course_sections = CourseSection.objects.filter(
        course__program=program,
        is_active=True
    ).select_related(
        'course',
        'instructor',
        'section_name',
        'academic_period'
    ).order_by('course__code', 'section_name__name')
    
    buildings = Building.objects.filter(
        is_active=True
    ).values('id', 'name', 'campus_id')
    
    classrooms = Classroom.objects.filter(
        is_active=True
    ).values('id', 'name', 'building_id', 'capacity')
    
    context = {
        'program': program,
        'schedule': schedule,
        'is_create': False,
        'academic_periods': academic_periods,
        'campuses': campuses,
        'course_sections': course_sections,
        'start_times': START_TIME_CHOICES,
        'end_times': END_TIME_CHOICES,
        'buildings': json.dumps(list(buildings), cls=DjangoJSONEncoder),
        'classrooms': json.dumps(list(classrooms), cls=DjangoJSONEncoder),
    }
    
    return render(request, 'accounts/schedule_form.html', context)


@login_required
def schedule_delete_view(request, program_id, schedule_id):
    """
    Ders programı silme
    """
    program = get_object_or_404(Program, id=program_id)
    schedule = get_object_or_404(Schedule, id=schedule_id, program=program)
    
    # YETKİ KONTROLÜ
    if not request.user.can_edit_program(program):
        messages.error(request, f'"{program.name}" programına erişim yetkiniz bulunmuyor.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        course_name = schedule.course_section.course.name
        schedule.delete()
        messages.success(request, f'"{course_name}" dersi başarıyla silindi.')
        return redirect('accounts:schedule_list', program_id=program.id)
    
    context = {
        'program': program,
        'schedule': schedule,
    }
    
    return render(request, 'accounts/schedule_delete_confirm.html', context)