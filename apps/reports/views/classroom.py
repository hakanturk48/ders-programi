"""
Classroom Availability Search View
Boş Derslik Arama Sistemi
"""
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from datetime import time
from collections import OrderedDict

from apps.resources.models import Classroom, Building, Campus
from apps.schedule.models import Schedule
from apps.courses.models import AcademicPeriod


# Saat seçenekleri (08:30 - 23:20 arası, 50 dakikalık periyotlar)
TIME_CHOICES_START = [
    ('08:30', '08:30'),
    ('09:30', '09:30'),
    ('10:30', '10:30'),
    ('11:30', '11:30'),
    ('12:30', '12:30'),
    ('13:30', '13:30'),
    ('14:30', '14:30'),
    ('15:30', '15:30'),
    ('16:30', '16:30'),
    ('17:30', '17:30'),
    ('18:30', '18:30'),
    ('19:30', '19:30'),
    ('20:30', '20:30'),
    ('21:30', '21:30'),
    ('22:30', '22:30'),
]

TIME_CHOICES_END = [
    ('09:20', '09:20'),
    ('10:20', '10:20'),
    ('11:20', '11:20'),
    ('12:20', '12:20'),
    ('13:20', '13:20'),
    ('14:20', '14:20'),
    ('15:20', '15:20'),
    ('16:20', '16:20'),
    ('17:20', '17:20'),
    ('18:20', '18:20'),
    ('19:20', '19:20'),
    ('20:20', '20:20'),
    ('21:20', '21:20'),
    ('22:20', '22:20'),
    ('23:20', '23:20'),
]

# Gün seçenekleri - INTEGER -> STRING dönüşümü için
DAY_CHOICES = [
    ('1', 'Pazartesi'),
    ('2', 'Salı'),
    ('3', 'Çarşamba'),
    ('4', 'Perşembe'),
    ('5', 'Cuma'),
    ('6', 'Cumartesi'),
    ('7', 'Pazar'),
]

# ✅ Schedule model'deki gün değerleri
DAY_MAPPING = {
    '1': 'PAZARTESI',
    '2': 'SALI',
    '3': 'CARSAMBA',
    '4': 'PERSEMBE',
    '5': 'CUMA',
    '6': 'CUMARTESI',
    '7': 'PAZAR',
}

# ✅ Ters mapping (modal için)
REVERSE_DAY_MAPPING = {
    'PAZARTESI': '1',
    'SALI': '2',
    'CARSAMBA': '3',
    'PERSEMBE': '4',
    'CUMA': '5',
    'CUMARTESI': '6',
    'PAZAR': '7',
}


def parse_time(time_str):
    """String saati time objesine çevir"""
    try:
        hour, minute = time_str.split(':')
        return time(int(hour), int(minute))
    except:
        return None


@login_required
def classroom_availability(request):
    """
    Boş derslik arama sayfası
    Gün ve saat aralığına göre müsait derslikleri listeler
    """
    # ✅ Geri dönüş URL'i
    next_url = request.GET.get('next', '')
    
    # Filtre değerleri
    selected_day = request.GET.get('day', '')
    start_time_str = request.GET.get('start_time', '')
    end_time_str = request.GET.get('end_time', '')
    campus_id = request.GET.get('campus', '')
    building_id = request.GET.get('building', '')
    min_capacity = request.GET.get('min_capacity', '')
    academic_period_id = request.GET.get('academic_period', '')
    
    available_classrooms = None
    
    # ✅ Akademik dönem ZORUNLU
    # Form gönderildiyse arama yap
    if selected_day and start_time_str and end_time_str and academic_period_id:
        # Saat objelerine çevir
        start_time = parse_time(start_time_str)
        end_time = parse_time(end_time_str)
        
        # ✅ Gün numarasını Schedule model formatına çevir
        day_string = DAY_MAPPING.get(selected_day)
        
        if start_time and end_time and start_time < end_time and day_string:
            # Tüm derslikleri al
            classrooms = Classroom.objects.filter(is_active=True).select_related(
                'building', 'building__campus'
            )
            
            # Kampüs filtresi
            if campus_id:
                classrooms = classrooms.filter(building__campus_id=campus_id)
            
            # Bina filtresi
            if building_id:
                classrooms = classrooms.filter(building_id=building_id)
            
            # Kapasite filtresi
            if min_capacity:
                try:
                    classrooms = classrooms.filter(capacity__gte=int(min_capacity))
                except ValueError:
                    pass
            
            # Her derslik için boşluk kontrolü
            available_classrooms = []
            
            for classroom in classrooms:
                # ✅ Çakışma kontrolü - STRING day kullan
                conflicting_schedules = Schedule.objects.filter(
                    classroom=classroom,
                    day=day_string,  # ✅ "PAZARTESI" gibi
                    start_time__lt=end_time,
                    end_time__gt=start_time,
                    academic_period_id=academic_period_id
                )
                
                if not conflicting_schedules.exists():
                    # Derslik boş - ekle
                    available_classrooms.append(classroom)
    
    # Dropdown için veriler
    campuses = Campus.objects.filter(is_active=True).order_by('name')
    buildings = Building.objects.filter(is_active=True).select_related('campus').order_by('campus__name', 'name')
    
    # ✅ TÜM akademik dönemleri getir
    academic_periods = AcademicPeriod.objects.all().order_by('-year', '-semester')
    
    context = {
        'time_choices_start': TIME_CHOICES_START,
        'time_choices_end': TIME_CHOICES_END,
        'campuses': campuses,
        'buildings': buildings,
        'academic_periods': academic_periods,
        'available_classrooms': available_classrooms,
        # Seçili değerler
        'selected_day': selected_day,
        'selected_start_time': start_time_str,
        'selected_end_time': end_time_str,
        'selected_campus': campus_id,
        'selected_building': building_id,
        'min_capacity': min_capacity,
        'selected_period': academic_period_id,
        # ✅ Geri dönüş URL'i
        'next_url': next_url,
    }
    
    return render(request, 'reports/classroom_availability.html', context)


@login_required
def classroom_schedule_detail(request, classroom_id):
    """
    Derslik programı detayı (modal için)
    Haftalık programı JSON/HTML olarak döndürür
    """
    classroom = get_object_or_404(Classroom, id=classroom_id)
    academic_period_id = request.GET.get('academic_period')
    
    # Derslik programını al
    schedules = Schedule.objects.filter(
        classroom=classroom
    ).select_related(
        'course_section__course',
        'course_section__course__program',
        'course_section__instructor',
        'academic_period'
    ).order_by('day', 'start_time')
    
    # Akademik dönem filtresi
    if academic_period_id:
        schedules = schedules.filter(academic_period_id=academic_period_id)
    
    # ✅ Haftalık program formatı - STRING day kullan
    weekly_schedule = OrderedDict()
    for day_num, day_name in DAY_CHOICES:
        # ✅ Numara -> String dönüşümü
        day_string = DAY_MAPPING.get(day_num)
        day_schedules = schedules.filter(day=day_string)
        weekly_schedule[day_name] = day_schedules
    
    context = {
        'classroom': classroom,
        'weekly_schedule': weekly_schedule,
    }
    
    return render(request, 'reports/classroom_schedule_modal_content.html', context)