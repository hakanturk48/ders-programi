"""
Course Management Views for Users
Kullanıcı için ders yönetimi (Admin benzeri)
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
from apps.courses.models import Course, CourseSection, AcademicPeriod
from apps.academic.models import Program
from apps.accounts.models import UserProgramPermission
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from datetime import datetime


@login_required
def user_course_list(request, program_id):
    """
    Kullanıcı için ders listesi (Admin benzeri)
    """
    program = get_object_or_404(Program, id=program_id)
    
    # YETKİ KONTROLÜ
    permission = UserProgramPermission.objects.filter(
        user=request.user,
        program=program,
        is_approved=True
    ).first()
    
    if not permission:
        messages.error(request, f'"{program.name}" programı için erişim yetkiniz bulunmuyor.')
        return redirect('accounts:dashboard')
    
    # ========================================
    # TOPLU İŞLEMLER (POST)
    # ========================================
    if request.method == 'POST':
        action = request.POST.get('action')
        selected_items = request.POST.getlist('selected_items')
        
        if not selected_items:
            messages.warning(request, 'Lütfen en az bir öğe seçin.')
            return redirect('accounts:user_course_list', program_id=program_id)
        
        # SİLME İŞLEMİ
        if action == 'delete':
            if not permission.can_delete:
                messages.error(request, 'Silme yetkiniz bulunmuyor.')
                return redirect('accounts:user_course_list', program_id=program_id)
            
            deleted_count = 0
            for item in selected_items:
                try:
                    # Format: "course_123" veya "course_123_section_456"
                    if 'section_' in item:
                        # Şube silme
                        parts = item.split('_')
                        course_id = parts[1]
                        section_id = parts[3]
                        section = CourseSection.objects.get(id=section_id, course_id=course_id)
                        section.delete()
                        deleted_count += 1
                    else:
                        # Ders silme (tüm şubeleriyle)
                        course_id = item.split('_')[1]
                        course = Course.objects.get(id=course_id, program=program)
                        course.delete()
                        deleted_count += 1
                except (Course.DoesNotExist, CourseSection.DoesNotExist):
                    continue
            
            if deleted_count > 0:
                messages.success(request, f'✅ {deleted_count} öğe başarıyla silindi.')
            else:
                messages.warning(request, 'Hiçbir öğe silinemedi.')
            
            return redirect('accounts:user_course_list', program_id=program_id)
        
        # EXCEL EXPORT İŞLEMİ
        elif action == 'export':
            # Seçili dersleri topla
            course_ids = set()
            section_ids = set()
            
            for item in selected_items:
                if 'section_' in item:
                    parts = item.split('_')
                    course_ids.add(int(parts[1]))
                    section_ids.add(int(parts[3]))
                else:
                    course_id = int(item.split('_')[1])
                    course_ids.add(course_id)
            
            # Excel oluştur
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = 'Dersler'
            
            # Başlık stili
            header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
            header_font = Font(bold=True, color='FFFFFF')
            header_alignment = Alignment(horizontal='center', vertical='center')
            
            # Başlıklar
            headers = [
                'Ders Kodu', 'Ders Adı', 'Şube', 'Öğretim Elemanı',
                'Yarıyıl', 'Teorik Saat', 'Uygulama Saati', 'Kredi', 'AKTS',
                'Ders Türü', 'Kontenjan', 'Akademik Dönem', 'Ders Yükü Sıfırlanacak mı?', 'Uzaktan Eğitim mi?'
            ]
            
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col_num)
                cell.value = header
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = header_alignment
            
            # Veri satırları
            row_num = 2
            courses = Course.objects.filter(id__in=course_ids).prefetch_related(
                'sections', 'sections__instructor', 'sections__academic_period'
            ).order_by('code')
            
            for course in courses:
                sections = course.sections.all()
                
                # Eğer section_ids belirtilmişse sadece onları al
                if section_ids:
                    sections = sections.filter(id__in=section_ids)
                
                if sections.exists():
                    for section in sections:
                        ws.cell(row=row_num, column=1).value = course.code
                        ws.cell(row=row_num, column=2).value = course.name
                        ws.cell(row=row_num, column=3).value = section.section_name
                        
                        # Öğretim elemanı
                        if section.instructor:
                            instructor_name = f"{section.instructor.get_title_display()} {section.instructor.first_name} {section.instructor.last_name}"
                            ws.cell(row=row_num, column=4).value = instructor_name
                        else:
                            ws.cell(row=row_num, column=4).value = '-'
                        
                        ws.cell(row=row_num, column=5).value = course.semester
                        ws.cell(row=row_num, column=6).value = course.theory_hours
                        ws.cell(row=row_num, column=7).value = course.practice_hours
                        ws.cell(row=row_num, column=8).value = course.credit
                        ws.cell(row=row_num, column=9).value = course.ects
                        ws.cell(row=row_num, column=10).value = 'Zorunlu' if course.course_type == 'ZORUNLU' else 'Seçmeli'
                        ws.cell(row=row_num, column=11).value = section.quota or 40
                        
                        # Akademik dönem - GÜVENLİ VERSİYON
                        if section.academic_period:
                            try:
                                # Year'ı int'e çevir
                                year = int(section.academic_period.year)
                                next_year = year + 1
                                
                                # Semester adını belirle
                                if section.academic_period.semester == 1:
                                    semester_name = "Güz"
                                elif section.academic_period.semester == 2:
                                    semester_name = "Bahar"
                                else:
                                    semester_name = "Yaz"
                                
                                # Birleştir
                                period_name = f"{year}-{next_year} {semester_name}"
                                ws.cell(row=row_num, column=12).value = period_name
                            except (ValueError, TypeError):
                                # Hata durumunda basit format
                                ws.cell(row=row_num, column=12).value = str(section.academic_period)
                        else:
                            ws.cell(row=row_num, column=12).value = '-'
                        
                        ws.cell(row=row_num, column=13).value = 'Evet' if section.reset_load else 'Hayır'
                        ws.cell(row=row_num, column=14).value = 'Evet' if section.is_online else 'Hayır'
                        
                        row_num += 1
                else:
                    # Şubesi olmayan ders
                    ws.cell(row=row_num, column=1).value = course.code
                    ws.cell(row=row_num, column=2).value = course.name
                    ws.cell(row=row_num, column=3).value = '-'
                    ws.cell(row=row_num, column=4).value = '-'
                    ws.cell(row=row_num, column=5).value = course.semester
                    ws.cell(row=row_num, column=6).value = course.theory_hours
                    ws.cell(row=row_num, column=7).value = course.practice_hours
                    ws.cell(row=row_num, column=8).value = course.credit
                    ws.cell(row=row_num, column=9).value = course.ects
                    ws.cell(row=row_num, column=10).value = 'Zorunlu' if course.course_type == 'ZORUNLU' else 'Seçmeli'
                    ws.cell(row=row_num, column=11).value = '-'
                    ws.cell(row=row_num, column=12).value = '-'
                    ws.cell(row=row_num, column=13).value = '-'
                    ws.cell(row=row_num, column=14).value = '-'
                    
                    row_num += 1
            
            # Sütun genişliklerini ayarla
            column_widths = [15, 40, 10, 30, 10, 12, 15, 8, 8, 12, 10, 20, 25, 20]
            for i, width in enumerate(column_widths, 1):
                ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = width
            
            # Dosyayı kaydet ve indir
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'dersler_{program.code}_{timestamp}.xlsx'
            
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            wb.save(response)
            
            return response
    
    # ========================================
    # NORMAL GET İŞLEMİ
    # ========================================
    
    # Dersleri getir (sections ve instructor bilgileriyle birlikte)
    courses = Course.objects.filter(
        program=program
    ).prefetch_related(
        'sections',
        'sections__instructor',
        'sections__academic_period'
    ).order_by('semester', 'code')
    
    # Arama
    search = request.GET.get('search', '')
    if search:
        courses = courses.filter(
            Q(code__icontains=search) | Q(name__icontains=search)
        )
    
    # Filtreler
    semester_filter = request.GET.get('semester', '')
    if semester_filter:
        courses = courses.filter(semester=semester_filter)
    
    course_type_filter = request.GET.get('course_type', '')
    if course_type_filter:
        courses = courses.filter(course_type=course_type_filter)
    
    # Toplam satır sayısını hesapla (her şube ayrı satır)
    total_rows = sum(max(course.sections.count(), 1) for course in courses)
    
    context = {
        'program': program,
        'courses': courses,
        'total_rows': total_rows,
        'user_permission': permission,
        'search_query': search,
        'semester_filter': semester_filter,
        'course_type_filter': course_type_filter,
        'semesters': range(1, 9),  # 8 yarıyıl
        'course_types': Course.COURSE_TYPE_CHOICES,
    }
    
    return render(request, 'accounts/course_list.html', context)


@login_required
def user_course_create(request, program_id):
    """
    Kullanıcı için ders ekleme (Inline Sections ile)
    """
    program = get_object_or_404(Program, id=program_id)
    
    # YETKİ KONTROLÜ - Sadece düzenleme yetkisi olanlar
    permission = UserProgramPermission.objects.filter(
        user=request.user,
        program=program,
        is_approved=True,
        can_edit=True
    ).first()
    
    if not permission:
        messages.error(request, f'"{program.name}" programı için düzenleme yetkiniz bulunmuyor.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        from django.db import transaction
        from apps.resources.models import Instructor
        
        # Form verilerini al
        code = request.POST.get('code', '').strip()
        name = request.POST.get('name', '').strip()
        semester = request.POST.get('semester')
        theory_hours = request.POST.get('theory_hours', 0)
        practice_hours = request.POST.get('practice_hours', 0)
        credit = request.POST.get('credit', 0)
        ects = request.POST.get('ects', 0)
        course_type = request.POST.get('course_type', 'ZORUNLU')
        
        # Validasyon
        if not code or not name:
            messages.error(request, 'Ders kodu ve adı zorunludur.')
        elif Course.objects.filter(code=code, program=program).exists():
            messages.error(request, f'Bu ders kodu ({code}) zaten mevcut.')
        else:
            try:
                with transaction.atomic():
                    # Ders oluştur
                    course = Course.objects.create(
                        code=code,
                        name=name,
                        program=program,
                        semester=int(semester) if semester else 1,
                        theory_hours=int(theory_hours) if theory_hours else 0,
                        practice_hours=int(practice_hours) if practice_hours else 0,
                        credit=int(credit) if credit else 0,
                        ects=int(ects) if ects else 0,
                        course_type=course_type,
                        is_active=True
                    )
                    
                    # Şubeleri oluştur
                    sections_created = 0
                    for key in request.POST.keys():
                        if key.startswith('sections[') and key.endswith('][section_name]'):
                            # sections[1][section_name] -> 1
                            section_id = key.split('[')[1].split(']')[0]
                            
                            section_name_id = request.POST.get(f'sections[{section_id}][section_name]', '').strip()
                            instructor_id = request.POST.get(f'sections[{section_id}][instructor]')
                            academic_period_id = request.POST.get(f'sections[{section_id}][academic_period]')
                            quota = request.POST.get(f'sections[{section_id}][quota]', 40)
                            reset_load = f'sections[{section_id}][reset_load]' in request.POST
                            is_online = f'sections[{section_id}][is_online]' in request.POST
                            
                            if section_name_id and instructor_id and academic_period_id:
                                try:
                                    from apps.courses.models import SectionDefinition
                                    section_definition = SectionDefinition.objects.get(id=section_name_id)
                                    instructor = Instructor.objects.get(id=instructor_id)
                                    academic_period = AcademicPeriod.objects.get(id=academic_period_id)
                                    
                                    CourseSection.objects.create(
                                        course=course,
                                        section_name=section_definition,
                                        instructor=instructor,
                                        academic_period=academic_period,
                                        quota=int(quota) if quota else 40,
                                        reset_load=reset_load,
                                        is_online=is_online,
                                        is_active=True
                                    )
                                    sections_created += 1
                                except (Instructor.DoesNotExist, AcademicPeriod.DoesNotExist, SectionDefinition.DoesNotExist):
                                    pass
                    
                    messages.success(
                        request, 
                        f'✅ "{course.name}" dersi başarıyla eklendi. ({sections_created} şube oluşturuldu)'
                    )
                    return redirect('accounts:user_course_list', program_id=program.id)
                    
            except Exception as e:
                messages.error(request, f'Hata oluştu: {str(e)}')
    
    # Form için veriler
    from apps.resources.models import Instructor
    from apps.courses.models import SectionDefinition
    
    instructors = Instructor.objects.filter(is_active=True).select_related('academic_unit').order_by('last_name', 'first_name')
    academic_periods = AcademicPeriod.objects.filter(is_current=True).order_by('-year', '-semester')
    section_definitions = SectionDefinition.objects.all().order_by('name')
    
    context = {
        'program': program,
        'instructors': instructors,
        'academic_periods': academic_periods,
        'section_definitions': section_definitions,
        'user_permission': permission,
        'course_types': Course.COURSE_TYPE_CHOICES,
    }
    
    return render(request, 'accounts/course_form.html', context)


@login_required
def user_course_edit(request, program_id, course_id):
    """
    Kullanıcı için ders düzenleme (Inline Sections ile)
    """
    program = get_object_or_404(Program, id=program_id)
    course = get_object_or_404(Course, id=course_id, program=program)
    
    # YETKİ KONTROLÜ
    permission = UserProgramPermission.objects.filter(
        user=request.user,
        program=program,
        is_approved=True,
        can_edit=True
    ).first()
    
    if not permission:
        messages.error(request, 'Düzenleme yetkiniz bulunmuyor.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        # Form verilerini al ve güncelle
        course.name = request.POST.get('name', '').strip()
        course.semester = int(request.POST.get('semester', 1))
        course.theory_hours = int(request.POST.get('theory_hours', 0))
        course.practice_hours = int(request.POST.get('practice_hours', 0))
        course.credit = int(request.POST.get('credit', 0))
        course.ects = int(request.POST.get('ects', 0))
        course.course_type = request.POST.get('course_type', 'ZORUNLU')
        
        if not course.name:
            messages.error(request, 'Ders adı zorunludur.')
        else:
            course.save()
            messages.success(request, f'✅ "{course.name}" dersi başarıyla güncellendi.')
            
            # Şubeleri yönetmek için detay sayfasına yönlendir
            return redirect('accounts:user_course_detail', program_id=program.id, course_id=course.id)
    
    # Form için veriler
    from apps.resources.models import Instructor
    from apps.courses.models import SectionDefinition
    
    instructors = Instructor.objects.filter(is_active=True).select_related('academic_unit').order_by('last_name', 'first_name')
    academic_periods = AcademicPeriod.objects.filter(is_current=True).order_by('-year', '-semester')
    section_definitions = SectionDefinition.objects.all().order_by('name')
    existing_sections = CourseSection.objects.filter(course=course).select_related('instructor', 'academic_period', 'section_name')
    
    context = {
        'program': program,
        'course': course,
        'instructors': instructors,
        'academic_periods': academic_periods,
        'section_definitions': section_definitions,
        'existing_sections': existing_sections,
        'user_permission': permission,
        'course_types': Course.COURSE_TYPE_CHOICES,
        'is_edit': True,
    }
    
    return render(request, 'accounts/course_form.html', context)


@login_required
def user_course_delete(request, program_id, course_id):
    """
    Kullanıcı için ders silme
    """
    program = get_object_or_404(Program, id=program_id)
    course = get_object_or_404(Course, id=course_id, program=program)
    
    # YETKİ KONTROLÜ
    permission = UserProgramPermission.objects.filter(
        user=request.user,
        program=program,
        is_approved=True,
        can_delete=True
    ).first()
    
    if not permission:
        messages.error(request, 'Silme yetkiniz bulunmuyor.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        course_name = course.name
        course.delete()
        messages.success(request, f'✅ "{course_name}" dersi başarıyla silindi.')
        return redirect('accounts:user_course_list', program_id=program.id)
    
    # Şube sayısını kontrol et
    section_count = CourseSection.objects.filter(course=course).count()
    
    context = {
        'program': program,
        'course': course,
        'section_count': section_count,
        'user_permission': permission,
    }
    
    return render(request, 'accounts/course_delete_confirm.html', context)