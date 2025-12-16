"""
Çakışma Kontrol Motoru
Ders programı çakışmalarını tespit eder
"""
from datetime import datetime, timedelta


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


def get_class_level(semester):
    """Dönem numarasından sınıf seviyesini hesapla"""
    if semester in [1, 2]:
        return 1
    elif semester in [3, 4]:
        return 2
    elif semester in [5, 6]:
        return 3
    elif semester in [7, 8]:
        return 4
    return None


def times_overlap(start1, end1, start2, end2):
    """
    İki saat aralığı çakışıyor mu?
    Örnek: 08:30-10:20 ile 09:30-11:20 çakışır
    """
    s1 = parse_time(start1)
    e1 = parse_time(end1)
    s2 = parse_time(start2)
    e2 = parse_time(end2)
    
    # Çakışma kontrolü: başlangıç < diğerinin sonu VE son > diğerinin başlangıcı
    return s1 < e2 and e1 > s2


def check_schedule_conflict(new_schedule, existing_schedules=None):
    """
    Yeni ders programı için çakışma kontrolü
    
    Args:
        new_schedule: Eklenecek Schedule objesi
        existing_schedules: Kontrol edilecek mevcut programlar (None ise DB'den çekilir)
    
    Returns:
        tuple: (has_conflict: bool, conflict_message: str or None)
    """
    from apps.schedule.models import Schedule
    
    # Eğer mevcut programlar verilmemişse, DB'den çek
    if existing_schedules is None:
        existing_schedules = Schedule.objects.filter(
            academic_period=new_schedule.academic_period,
            day=new_schedule.day
        ).exclude(
            id=new_schedule.id if new_schedule.id else None
        ).select_related(
            'course_section__course',
            'course_section__instructor',
            'classroom'
        )
    
    # Yeni dersin bilgileri
    new_instructor = new_schedule.course_section.instructor
    new_classroom = new_schedule.classroom
    new_course = new_schedule.course_section.course
    new_section = new_schedule.course_section.section_name
    new_class_level = get_class_level(new_course.semester)
    new_reset_load = new_schedule.course_section.reset_load
    new_course_type = new_course.course_type
    
    # Her mevcut ders programı ile kontrol et
    for existing in existing_schedules:
        # Saat çakışması var mı?
        if not times_overlap(
            new_schedule.start_time, new_schedule.end_time,
            existing.start_time, existing.end_time
        ):
            continue  # Saatler çakışmıyorsa, bir sonraki programa geç
        
        # Mevcut dersin bilgileri
        existing_instructor = existing.course_section.instructor
        existing_classroom = existing.classroom
        existing_course = existing.course_section.course
        existing_section = existing.course_section.section_name
        existing_class_level = get_class_level(existing_course.semester)
        existing_reset_load = existing.course_section.reset_load
        existing_course_type = existing.course_type
        
        # TimeField'ları string'e çevir (gösterim için)
        existing_start_str = existing.start_time.strftime('%H:%M') if hasattr(existing.start_time, 'strftime') else existing.start_time
        existing_end_str = existing.end_time.strftime('%H:%M') if hasattr(existing.end_time, 'strftime') else existing.end_time
        
        # ========================================
        # ÇAKIŞMA 1: AYNI DERSLİK
        # ========================================
        if new_classroom.id == existing_classroom.id:
            return (
                True,
                f"❌ DERSLİK ÇAKIŞMASI: {existing_classroom.name} dersliği "
                f"{existing.get_day_display()} günü {existing_start_str}-{existing_end_str} "
                f"saatinde zaten kullanılıyor ({existing.course_section.course.code} - "
                f"{existing.course_section.instructor.get_short_name()})"
            )
        
        # ========================================
        # ÇAKIŞMA 2: AYNI ÖĞRETİM ELEMANI
        # ========================================
        if new_instructor.id == existing_instructor.id:
            return (
                True,
                f"❌ ÖĞRETİM ELEMANI ÇAKIŞMASI: {existing_instructor.get_full_name()} "
                f"{existing.get_day_display()} günü {existing_start_str}-{existing_end_str} "
                f"saatinde zaten ders veriyor ({existing.course_section.course.code})"
            )
        
        # ========================================
        # FARKI SINIF SEVİYESİ → İZİN VER
        # ========================================
        if new_class_level != existing_class_level:
            continue  # Farklı sınıf seviyeleri, çakışma yok
        
        # ========================================
        # MUAFİYET 1: DERS YÜKÜ SIFIR
        # ========================================
        # En az birinin reset_load=True olması yeterli
        if new_reset_load or existing_reset_load:
            continue  # Muaf, çakışma yok
        
        # ========================================
        # MUAFİYET 2: AYNI DERSİN FARKLI ŞUBELERİ
        # ========================================
        # section_name ForeignKey olduğu için .name ile karşılaştır
        new_section_name = new_section.name if hasattr(new_section, 'name') else str(new_section)
        existing_section_name = existing_section.name if hasattr(existing_section, 'name') else str(existing_section)
        
        if (new_course.code == existing_course.code and 
            new_section_name != existing_section_name):
            continue  # Aynı dersin farklı şubeleri, muaf
        
        # ========================================
        # MUAFİYET 3: HER İKİSİ DE SEÇMELİ
        # ========================================
        if new_course_type == 'SECMELI' and existing_course_type == 'SECMELI':
            continue  # Her ikisi de seçmeli, muaf
        
        # ========================================
        # ÇAKIŞMA 3: ZORUNLU DERSLER
        # ========================================
        # Buraya kadar geldiyse ve en az biri zorunlu ise çakışma var
        if new_course_type == 'ZORUNLU' or existing_course_type == 'ZORUNLU':
            return (
                True,
                f"❌ ZORUNLU DERS ÇAKIŞMASI: {new_course.code} ({new_course_type}) ile "
                f"{existing_course.code} ({existing_course_type}) aynı sınıf seviyesinde "
                f"({new_class_level}. Sınıf) ve aynı saatte olamaz. "
                f"({existing.get_day_display()} {existing_start_str}-{existing_end_str})"
            )
        
        # ========================================
        # ÇAKIŞMA 4: DİĞER DURUMLAR
        # ========================================
        # Buraya nadiren gelir (her ikisi de seçmeli değil ama zorunlu da değil)
        return (
            True,
            f"❌ ÇAKIŞMA: {new_course.code} ile {existing_course.code} "
            f"aynı sınıf seviyesinde ({new_class_level}. Sınıf) ve "
            f"aynı saatte olamaz. ({existing.get_day_display()} "
            f"{existing_start_str}-{existing_end_str})"
        )
    
    # Çakışma yok
    return (False, None)


def get_conflicts_for_cell(day, start_time, end_time, class_level, academic_period, exclude_id=None):
    """
    Belirli bir hücredeki (gün + saat + sınıf) çakışmaları listele
    
    Args:
        day: Gün (PAZARTESI, SALI, vb.)
        start_time: Başlangıç saati (08:30)
        end_time: Bitiş saati (10:20)
        class_level: Sınıf seviyesi (1, 2, 3, 4)
        academic_period: Akademik dönem objesi
        exclude_id: Hariç tutulacak Schedule ID (düzenleme sırasında)
    
    Returns:
        list: Çakışan ders programları listesi
    """
    from apps.schedule.models import Schedule
    
    # Aynı gün ve akademik dönemdeki tüm dersler
    schedules = Schedule.objects.filter(
        day=day,
        academic_period=academic_period
    ).select_related(
        'course_section__course',
        'course_section__instructor',
        'classroom'
    )
    
    if exclude_id:
        schedules = schedules.exclude(id=exclude_id)
    
    conflicts = []
    
    for schedule in schedules:
        # Saat çakışması var mı?
        if not times_overlap(start_time, end_time, schedule.start_time, schedule.end_time):
            continue
        
        # Sınıf seviyesi aynı mı?
        schedule_class_level = get_class_level(schedule.course_section.course.semester)
        if schedule_class_level != class_level:
            continue
        
        conflicts.append(schedule)
    
    return conflicts