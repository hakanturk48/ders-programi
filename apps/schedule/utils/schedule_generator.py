"""
Ders programı tablo oluşturucu - V2
Çoklu saat dilimi desteği ile
"""
from datetime import datetime, timedelta


def get_class_level(semester):
    """Dönem numarasından sınıf seviyesini hesapla"""
    if semester in [1, 2]:
        return 1  # 1. Sınıf
    elif semester in [3, 4]:
        return 2  # 2. Sınıf
    elif semester in [5, 6]:
        return 3  # 3. Sınıf
    elif semester in [7, 8]:
        return 4  # 4. Sınıf
    return None


def parse_time(time_obj):
    """
    Saat objesini veya string'ini datetime objesine çevir
    TimeField (datetime.time) veya string kabul eder
    """
    from datetime import time
    
    # Eğer zaten datetime.time objesi ise, datetime'a çevir
    if isinstance(time_obj, time):
        return datetime.combine(datetime.today(), time_obj)
    
    # Eğer string ise, parse et
    if isinstance(time_obj, str):
        return datetime.strptime(time_obj, '%H:%M')
    
    # Diğer durumlarda (datetime ise) olduğu gibi döndür
    return time_obj


def get_time_slots_between(start_time, end_time):
    """
    Başlangıç ve bitiş saatleri arasındaki tüm 50 dakikalık dilimleri döndür
    Örnek: 08:30-10:20 → ['08:30-09:20', '09:30-10:20']
    """
    slots = []
    
    # Saatleri datetime'a çevir
    current = parse_time(start_time)
    end = parse_time(end_time)
    
    # 50 dakikalık dilimler halinde ilerle
    while current < end:
        slot_end = current + timedelta(minutes=50)
        
        # Eğer slot sonu, ders bitişini geçiyorsa, ders bitişinde kes
        if slot_end > end:
            slot_end = end
        
        slot_key = f"{current.strftime('%H:%M')}-{slot_end.strftime('%H:%M')}"
        slots.append(slot_key)
        
        # Sonraki dilime geç (10 dakika ara + 50 dakika ders = 60 dakika)
        current = current + timedelta(hours=1)
    
    return slots


def generate_schedule_table(schedules, program):
    """
    Ders programlarını tablo formatına dönüştür
    Çoklu saat dilimine yayılan dersler için destek eklenmiştir
    
    Returns:
        dict: {
            'PAZARTESI': {
                '08:30-09:20': {1: [...], 2: [...], 3: [...], 4: [...]},
                ...
            },
            ...
        }
    """
    
    # Boş tablo yapısı
    DAYS = ['PAZARTESI', 'SALI', 'CARSAMBA', 'PERSEMBE', 'CUMA', 'CUMARTESI', 'PAZAR']
    
    TIME_SLOTS = [
        ('08:30', '09:20'),
        ('09:30', '10:20'),
        ('10:30', '11:20'),
        ('11:30', '12:20'),
        ('12:30', '13:20'),
        ('13:30', '14:20'),
        ('14:30', '15:20'),
        ('15:30', '16:20'),
        ('16:30', '17:20'),
        ('17:30', '18:20'),
        ('18:30', '19:20'),
        ('19:30', '20:20'),
        ('20:30', '21:20'),
        ('21:30', '22:20'),
        ('22:30', '23:20')
    ]
    
    # Tablo oluştur
    table = {}
    for day in DAYS:
        table[day] = {}
        for start, end in TIME_SLOTS:
            time_key = f"{start}-{end}"
            table[day][time_key] = {
                1: [],  # 1. Sınıf
                2: [],  # 2. Sınıf
                3: [],  # 3. Sınıf
                4: []   # 4. Sınıf
            }
    
    # Ders programlarını yerleştir
    for schedule in schedules:
        # Gün adını normalize et
        day = schedule.get_day_display().upper()
        if day not in table:
            continue
        
        # Sınıf seviyesi
        class_level = get_class_level(schedule.course_section.course.semester)
        if not class_level:
            continue
        
        # Ders bilgileri
        course_info = {
            'id': schedule.id,
            'code': schedule.course_section.course.code,
            'name': schedule.course_section.course.name,
            'section': schedule.course_section.section_name,
            'instructor': str(schedule.course_section.instructor),
            'instructor_title': schedule.course_section.instructor.get_title_display(),
            'classroom': schedule.classroom.name,
            'building': schedule.building.name,
            'campus': schedule.campus.name,
            'reset_load': schedule.course_section.reset_load,
            'is_online': schedule.course_section.is_online,
            'course_type': schedule.course_section.course.get_course_type_display(),
            'theory_hours': schedule.course_section.course.theory_hours,
            'practice_hours': schedule.course_section.course.practice_hours,
            'start_time': schedule.start_time,  # Asıl başlangıç saati
            'end_time': schedule.end_time,      # Asıl bitiş saati
        }
        
        # Dersin kapladığı tüm saat dilimlerini bul
        time_slots = get_time_slots_between(schedule.start_time, schedule.end_time)
        
        # Her saat dilimine dersi ekle
        for time_slot in time_slots:
            if time_slot in table[day]:
                # Eğer bu ders zaten bu hücrede yoksa ekle (tekrar eklemeyi önle)
                existing_courses = table[day][time_slot][class_level]
                if not any(c['id'] == course_info['id'] for c in existing_courses):
                    table[day][time_slot][class_level].append(course_info)
    
    return table


def get_time_slots():
    """Tüm saat dilimlerini döndür"""
    return [
        '08:30-09:20',
        '09:30-10:20',
        '10:30-11:20',
        '11:30-12:20',
        '12:30-13:20',
        '13:30-14:20',
        '14:30-15:20',
        '15:30-16:20',
        '16:30-17:20',
        '17:30-18:20',
        '18:30-19:20',
        '19:30-20:20',
        '20:30-21:20',
        '21:30-22:20',
        '22:30-23:20'
    ]


def get_days():
    """Tüm günleri döndür"""
    return ['PAZARTESI', 'SALI', 'CARSAMBA', 'PERSEMBE', 'CUMA', 'CUMARTESI', 'PAZAR']