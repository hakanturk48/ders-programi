"""
Test verisi oluşturma scripti
Bu scripti çalıştırarak sistemi test edebilirsiniz

Kullanım:
python manage.py shell < test_data.py
veya
python manage.py shell
>>> exec(open('test_data.py').read())
"""

from datetime import time, date
from apps.academic.models import Campus, AcademicUnit, Program
from apps.resources.models import Classroom, Instructor
from apps.courses.models import AcademicPeriod, Course, CourseSection
from apps.schedule.models import TimeSlot

print("Test verileri oluşturuluyor...")

# 1. KAMPÜS OLUŞTUR
print("\n1. Kampüsler...")
merkez_kampus, _ = Campus.objects.get_or_create(
    code="MERKEZ",
    defaults={
        'name': 'Merkez Kampüs',
        'address': 'Bartın Üniversitesi, Merkez Kampüs',
        'is_active': True
    }
)
print(f"   ✓ {merkez_kampus}")

# 2. AKADEMİK BİRİMLER OLUŞTUR
print("\n2. Akademik Birimler...")
muhendislik, _ = AcademicUnit.objects.get_or_create(
    code="MUH",
    defaults={
        'name': 'Mühendislik Fakültesi',
        'unit_type': 'FAKULTE',
        'campus': merkez_kampus,
        'is_active': True
    }
)
print(f"   ✓ {muhendislik}")

# 3. PROGRAMLAR OLUŞTUR
print("\n3. Programlar...")
bilgisayar_muh, _ = Program.objects.get_or_create(
    code="BIL",
    defaults={
        'name': 'Bilgisayar Mühendisliği',
        'program_type': 'LISANS',
        'education_type': 'NORMAL',
        'academic_unit': muhendislik,
        'total_semesters': 8,
        'is_active': True
    }
)
print(f"   ✓ {bilgisayar_muh}")

# 4. DERSLİKLER OLUŞTUR
print("\n4. Derslikler...")
derslikler = [
    ('A-101', 'A101', 40, 'SINIF', 'A Blok', '1'),
    ('A-102', 'A102', 35, 'SINIF', 'A Blok', '1'),
    ('A-201', 'A201', 50, 'AMFI', 'A Blok', '2'),
    ('B-101', 'B101', 30, 'LAB', 'B Blok', '1'),
]

for name, code, capacity, room_type, building, floor in derslikler:
    classroom, created = Classroom.objects.get_or_create(
        code=code,
        defaults={
            'name': name,
            'capacity': capacity,
            'room_type': room_type,
            'building': building,
            'floor': floor,
            'campus': merkez_kampus,
            'is_active': True
        }
    )
    if created:
        print(f"   ✓ {classroom}")

# 5. ÖĞRETİM ELEMANLARI OLUŞTUR
print("\n5. Öğretim Elemanları...")
hocalar = [
    ('Ahmet', 'Yılmaz', '12345', 'PROF', 'ahmet.yilmaz@example.com'),
    ('Mehmet', 'Demir', '12346', 'DOC', 'mehmet.demir@example.com'),
    ('Ayşe', 'Kaya', '12347', 'DR_OGR_UYESI', 'ayse.kaya@example.com'),
    ('Fatma', 'Şahin', '12348', 'OGR_GOR', 'fatma.sahin@example.com'),
]

for first_name, last_name, staff_id, title, email in hocalar:
    instructor, created = Instructor.objects.get_or_create(
        staff_id=staff_id,
        defaults={
            'first_name': first_name,
            'last_name': last_name,
            'title': title,
            'email': email,
            'academic_unit': muhendislik,
            'is_active': True
        }
    )
    if created:
        print(f"   ✓ {instructor}")

# 6. AKADEMİK DÖNEM OLUŞTUR
print("\n6. Akademik Dönem...")
donem_2024_guz, _ = AcademicPeriod.objects.get_or_create(
    year="2024-2025",
    semester="GUZ",
    defaults={
        'start_date': date(2024, 9, 16),
        'end_date': date(2025, 1, 31),
        'is_current': True
    }
)
print(f"   ✓ {donem_2024_guz}")

# 7. DERSLER OLUŞTUR
print("\n7. Dersler...")
dersler = [
    ('BIL101', 'Programlama I', 1, 3, 2, 4, 6, 'ZORUNLU'),
    ('BIL102', 'Veri Yapıları', 2, 3, 2, 4, 6, 'ZORUNLU'),
    ('BIL201', 'Veritabanı Yönetimi', 3, 3, 2, 4, 6, 'ZORUNLU'),
    ('BIL202', 'Web Programlama', 4, 2, 2, 3, 5, 'SECMELI'),
]

for code, name, semester, theory, practice, credit, ects, course_type in dersler:
    course, created = Course.objects.get_or_create(
        code=code,
        program=bilgisayar_muh,
        defaults={
            'name': name,
            'semester': semester,
            'theory_hours': theory,
            'practice_hours': practice,
            'credit': credit,
            'ects': ects,
            'course_type': course_type,
            'is_active': True
        }
    )
    if created:
        print(f"   ✓ {course}")

# 8. DERS ŞUBELERİ OLUŞTUR
print("\n8. Ders Şubeleri...")
ahmet = Instructor.objects.get(staff_id='12345')
mehmet = Instructor.objects.get(staff_id='12346')
ayse = Instructor.objects.get(staff_id='12347')

dersler_list = Course.objects.filter(program=bilgisayar_muh)
for idx, course in enumerate(dersler_list):
    # Her derse A ve B şubesi
    for section_name in ['A', 'B']:
        instructor = [ahmet, mehmet, ayse][idx % 3]
        section, created = CourseSection.objects.get_or_create(
            course=course,
            section_name=section_name,
            academic_period=donem_2024_guz,
            defaults={
                'instructor': instructor,
                'quota': 40,
                'is_active': True
            }
        )
        if created:
            print(f"   ✓ {section}")

# 9. ZAMAN DİLİMLERİ OLUŞTUR
print("\n9. Zaman Dilimleri...")
gunler = ['PAZARTESI', 'SALI', 'CARSAMBA', 'PERSEMBE', 'CUMA']
saatler = [
    (time(8, 0), time(9, 0)),
    (time(9, 0), time(10, 0)),
    (time(10, 0), time(11, 0)),
    (time(11, 0), time(12, 0)),
    (time(13, 0), time(14, 0)),
    (time(14, 0), time(15, 0)),
    (time(15, 0), time(16, 0)),
    (time(16, 0), time(17, 0)),
]

slot_order = 1
for gun in gunler:
    for start, end in saatler:
        timeslot, created = TimeSlot.objects.get_or_create(
            day=gun,
            start_time=start,
            end_time=end,
            defaults={
                'slot_order': slot_order,
                'is_active': True
            }
        )
        if created:
            slot_order += 1

print(f"   ✓ {TimeSlot.objects.count()} zaman dilimi oluşturuldu")

print("\n" + "="*50)
print("✅ Test verileri başarıyla oluşturuldu!")
print("="*50)
print("\nOluşturulan veriler:")
print(f"  • Kampüs: {Campus.objects.count()}")
print(f"  • Akademik Birim: {AcademicUnit.objects.count()}")
print(f"  • Program: {Program.objects.count()}")
print(f"  • Derslik: {Classroom.objects.count()}")
print(f"  • Öğretim Elemanı: {Instructor.objects.count()}")
print(f"  • Akademik Dönem: {AcademicPeriod.objects.count()}")
print(f"  • Ders: {Course.objects.count()}")
print(f"  • Ders Şubesi: {CourseSection.objects.count()}")
print(f"  • Zaman Dilimi: {TimeSlot.objects.count()}")
print("\nAdmin panelinden bu verileri görebilirsiniz:")
print("http://127.0.0.1:8000/admin/")