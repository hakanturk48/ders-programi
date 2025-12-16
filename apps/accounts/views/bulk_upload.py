"""
Accounts Bulk Upload Views
Excel ile toplu ders yükleme (Courses'tan adapte - YETKİ KONTROLÜ EKLENDİ)
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.accounts.forms_bulk import BulkCourseUploadForm
from apps.accounts.utils_excel import parse_excel_file
from apps.courses.models import Course, CourseSection, AcademicPeriod, SectionDefinition
from apps.resources.models import Instructor
from apps.academic.models import Program
from apps.accounts.models import UserProgramPermission


@login_required
def bulk_course_upload(request):
    """
    Excel ile toplu ders yükleme - İlk adım
    Kullanıcı sadece yetkili olduğu programlara yükleyebilir
    """
    if request.method == 'POST':
        form = BulkCourseUploadForm(user=request.user, data=request.POST, files=request.FILES)
        
        if form.is_valid():
            program = form.cleaned_data['program']
            academic_period = form.cleaned_data['academic_period']
            excel_file = request.FILES['excel_file']
            
            # YETKİ KONTROLÜ
            permission = UserProgramPermission.objects.filter(
                user=request.user,
                program=program,
                is_approved=True,
                can_edit=True
            ).first()
            
            if not permission:
                messages.error(
                    request,
                    f'"{program.name}" programı için düzenleme yetkiniz bulunmuyor.'
                )
                return redirect('accounts:dashboard')
            
            # Excel'i oku
            try:
                rows = parse_excel_file(excel_file)
                
                # Session'a kaydet (önizleme için)
                request.session['upload_data'] = {
                    'program_id': program.id,
                    'academic_period_id': academic_period.id,
                    'rows': rows
                }
                
                messages.success(
                    request,
                    f'✅ {len(rows)} satır başarıyla okundu. Lütfen öğretim elemanlarını seçin.'
                )
                
                # Önizleme sayfasına yönlendir
                return redirect('accounts:bulk_upload_preview')
            
            except ValidationError as e:
                messages.error(request, str(e))
            except Exception as e:
                messages.error(request, f'Excel dosyası okunurken hata oluştu: {str(e)}')
    else:
        form = BulkCourseUploadForm(user=request.user)
    
    context = {
        'form': form,
        'title': 'Excel ile Toplu Ders Yükleme',
    }
    
    return render(request, 'accounts/bulk_upload.html', context)


@login_required
def bulk_course_upload_preview(request):
    """
    Yüklenen derslerin önizlemesi ve öğretim elemanı seçimi
    """
    upload_data = request.session.get('upload_data')
    
    if not upload_data:
        messages.error(request, 'Önce Excel dosyası yüklemelisiniz.')
        return redirect('accounts:bulk_upload')
    
    # Program yetki kontrolü
    try:
        program = Program.objects.get(id=upload_data['program_id'])
        
        permission = UserProgramPermission.objects.filter(
            user=request.user,
            program=program,
            is_approved=True,
            can_edit=True
        ).first()
        
        if not permission:
            messages.error(request, f'"{program.name}" programı için yetkiniz bulunmuyor.')
            del request.session['upload_data']
            return redirect('accounts:dashboard')
    
    except Program.DoesNotExist:
        messages.error(request, 'Program bulunamadı.')
        del request.session['upload_data']
        return redirect('accounts:bulk_upload')
    
    if request.method == 'POST':
        # Formdan öğretim elemanı seçimlerini al
        try:
            with transaction.atomic():
                academic_period = AcademicPeriod.objects.get(id=upload_data['academic_period_id'])
                
                created_courses = 0
                created_sections = 0
                updated_courses = 0
                errors = []
                
                for idx, row in enumerate(upload_data['rows']):
                    # Öğretim elemanını formdan al
                    instructor_id = request.POST.get(f'instructor_{idx}')
                    
                    if not instructor_id:
                        errors.append(
                            f"Satır {row['row_number']}: Öğretim elemanı seçilmedi"
                        )
                        continue
                    
                    try:
                        instructor = Instructor.objects.get(id=instructor_id, is_active=True)
                    except Instructor.DoesNotExist:
                        errors.append(
                            f"Satır {row['row_number']}: Geçersiz öğretim elemanı"
                        )
                        continue
                    
                    # Ders oluştur/güncelle
                    course, course_created = Course.objects.get_or_create(
                        code=row['course_code'],
                        program=program,
                        defaults={
                            'name': row['course_name'],
                            'semester': row['semester'],
                            'theory_hours': row['theory_hours'],
                            'practice_hours': row['practice_hours'],
                            'credit': row['credit'],
                            'ects': row['ects'],
                            'course_type': row['course_type'],
                            'is_active': True
                        }
                    )
                    
                    if course_created:
                        created_courses += 1
                    else:
                        # Mevcut dersi güncelle
                        course.name = row['course_name']
                        course.semester = row['semester']
                        course.theory_hours = row['theory_hours']
                        course.practice_hours = row['practice_hours']
                        course.credit = row['credit']
                        course.ects = row['ects']
                        course.course_type = row['course_type']
                        course.save()
                        updated_courses += 1
                    
                    # ============================================
                    # ŞUBE İŞLEMİ: String → ForeignKey ✨
                    # ============================================
                    section_name_str = row['section_name'].strip().upper()
                    
                    # Şube tanımını bul veya oluştur
                    section_def, _ = SectionDefinition.objects.get_or_create(
                        name=section_name_str,
                        defaults={
                            'order': 0,
                            'is_active': True
                        }
                    )
                    
                    # ============================================
                    # FIX: Manuel kontrol (get_or_create ForeignKey ile çalışmıyor) ✨
                    # ============================================
                    # Aynı ders + dönem + şube adı (string olarak) var mı kontrol et
                    existing_section = CourseSection.objects.filter(
                        course=course,
                        academic_period=academic_period,
                        section_name__name=section_name_str  # ✅ String olarak şube adını kontrol et
                    ).first()
                    
                    if existing_section:
                        # Mevcut şubeyi güncelle
                        existing_section.instructor = instructor
                        existing_section.reset_load = row.get('reset_load', False)
                        existing_section.is_online = row.get('is_online', False)
                        existing_section.save()
                        section_created = False
                    else:
                        # Yeni şube oluştur
                        CourseSection.objects.create(
                            course=course,
                            section_name=section_def,  # ✅ ForeignKey
                            academic_period=academic_period,
                            instructor=instructor,
                            quota=40,
                            is_active=True,
                            reset_load=row.get('reset_load', False),
                            is_online=row.get('is_online', False),
                        )
                        created_sections += 1
                        section_created = True
                
                # Session'ı temizle
                del request.session['upload_data']
                
                # Sonuç mesajı
                success_msg = f'✅ İşlem tamamlandı! '
                if created_courses > 0:
                    success_msg += f'{created_courses} yeni ders, '
                if updated_courses > 0:
                    success_msg += f'{updated_courses} ders güncellendi, '
                success_msg += f'{created_sections} şube oluşturuldu.'
                
                messages.success(request, success_msg)
                
                if errors:
                    for error in errors[:5]:  # İlk 5 hatayı göster
                        messages.warning(request, error)
                
                return redirect('accounts:schedule_list', program_id=program.id)
        
        except Exception as e:
            messages.error(request, f'Hata oluştu: {str(e)}')
    
    # Önizleme için verileri hazırla
    try:
        rows = upload_data['rows']
        academic_period = AcademicPeriod.objects.get(id=upload_data['academic_period_id'])
        instructors = Instructor.objects.filter(
            is_active=True
        ).select_related('academic_unit').order_by('last_name', 'first_name')
        
        context = {
            'rows': rows,
            'instructors': instructors,
            'program': program,
            'academic_period': academic_period,
            'title': 'Önizleme ve Öğretim Elemanı Seçimi',
        }
        
        return render(request, 'accounts/bulk_upload_preview.html', context)
    
    except Exception as e:
        messages.error(request, f'Önizleme hazırlanırken hata oluştu: {str(e)}')
        return redirect('accounts:bulk_upload')