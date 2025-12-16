"""
CourseSection Management Views for Users
Kullanıcı için şube yönetimi (Admin benzeri inline)
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from apps.courses.models import Course, CourseSection, AcademicPeriod, SectionDefinition  # ✨ SectionDefinition eklendi
from apps.resources.models import Instructor
from apps.academic.models import Program
from apps.accounts.models import UserProgramPermission


@login_required
def user_course_detail(request, program_id, course_id):
    """
    Ders detayı ve şube listesi (Admin inline benzeri)
    """
    program = get_object_or_404(Program, id=program_id)
    course = get_object_or_404(Course, id=course_id, program=program)
    
    # YETKİ KONTROLÜ
    permission = UserProgramPermission.objects.filter(
        user=request.user,
        program=program,
        is_approved=True
    ).first()
    
    if not permission:
        messages.error(request, 'Erişim yetkiniz bulunmuyor.')
        return redirect('accounts:dashboard')
    
    # Şubeleri getir
    sections = CourseSection.objects.filter(
        course=course
    ).select_related('instructor', 'academic_period').order_by('section_name')
    
    context = {
        'program': program,
        'course': course,
        'sections': sections,
        'user_permission': permission,
    }
    
    return render(request, 'accounts/course_detail.html', context)


@login_required
def user_section_create(request, program_id, course_id):
    """
    Şube ekleme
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
        section_name = request.POST.get('section_name', '').strip()
        instructor_id = request.POST.get('instructor')
        academic_period_id = request.POST.get('academic_period')
        quota = request.POST.get('quota', 40)
        reset_load = request.POST.get('reset_load') == 'on'
        is_online = request.POST.get('is_online') == 'on'
        
        # Validasyon
        if not section_name:
            messages.error(request, 'Şube adı zorunludur.')
        elif not instructor_id:
            messages.error(request, 'Öğretim elemanı seçimi zorunludur.')
        elif not academic_period_id:
            messages.error(request, 'Akademik dönem seçimi zorunludur.')
        else:
            try:
                instructor = Instructor.objects.get(id=instructor_id, is_active=True)
                academic_period = AcademicPeriod.objects.get(id=academic_period_id)
                
                # ============================================
                # YENİ: Şube tanımını bul/oluştur ✨
                # ============================================
                section_name_str = section_name.strip().upper()
                
                # Şube tanımını bul veya oluştur
                section_def, _ = SectionDefinition.objects.get_or_create(
                    name=section_name_str,
                    defaults={
                        'order': 0,
                        'is_active': True
                    }
                )
                
                # Aynı şube zaten var mı kontrol et
                if CourseSection.objects.filter(
                    course=course, 
                    section_name=section_def,
                    academic_period=academic_period
                ).exists():
                    messages.error(request, f'Bu dönem için "{section_name_str}" şubesi zaten mevcut.')
                else:
                    # ============================================
                    # DEĞİŞTİRİLDİ: ForeignKey kullan ✨
                    # ============================================
                    # Şube oluştur
                    CourseSection.objects.create(
                        course=course,
                        section_name=section_def,  # ✅ ForeignKey (önceden string'di)
                        instructor=instructor,
                        academic_period=academic_period,
                        quota=int(quota) if quota else 40,
                        reset_load=reset_load,
                        is_online=is_online,
                        is_active=True
                    )
                    
                    messages.success(request, f'✅ "{section_name_str}" şubesi başarıyla eklendi.')
                    return redirect('accounts:user_course_detail', program_id=program.id, course_id=course.id)
            
            except Instructor.DoesNotExist:
                messages.error(request, 'Geçersiz öğretim elemanı.')
            except AcademicPeriod.DoesNotExist:
                messages.error(request, 'Geçersiz akademik dönem.')
            except Exception as e:
                messages.error(request, f'Hata oluştu: {str(e)}')
    
    # Form için veriler
    instructors = Instructor.objects.filter(is_active=True).select_related('academic_unit').order_by('last_name', 'first_name')
    academic_periods = AcademicPeriod.objects.filter(is_current=True).order_by('-year', '-semester')
    
    context = {
        'program': program,
        'course': course,
        'instructors': instructors,
        'academic_periods': academic_periods,
        'user_permission': permission,
    }
    
    return render(request, 'accounts/section_form.html', context)


@login_required
def user_section_edit(request, program_id, course_id, section_id):
    """
    Şube düzenleme
    """
    program = get_object_or_404(Program, id=program_id)
    course = get_object_or_404(Course, id=course_id, program=program)
    section = get_object_or_404(CourseSection, id=section_id, course=course)
    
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
        instructor_id = request.POST.get('instructor')
        academic_period_id = request.POST.get('academic_period')
        quota = request.POST.get('quota', 40)
        reset_load = request.POST.get('reset_load') == 'on'
        is_online = request.POST.get('is_online') == 'on'
        
        if not instructor_id or not academic_period_id:
            messages.error(request, 'Öğretim elemanı ve akademik dönem zorunludur.')
        else:
            try:
                instructor = Instructor.objects.get(id=instructor_id, is_active=True)
                academic_period = AcademicPeriod.objects.get(id=academic_period_id)
                
                # Güncelle
                section.instructor = instructor
                section.academic_period = academic_period
                section.quota = int(quota) if quota else 40
                section.reset_load = reset_load
                section.is_online = is_online
                section.save()
                
                messages.success(request, f'✅ "{section.section_name}" şubesi başarıyla güncellendi.')
                return redirect('accounts:user_course_detail', program_id=program.id, course_id=course.id)
            
            except (Instructor.DoesNotExist, AcademicPeriod.DoesNotExist):
                messages.error(request, 'Geçersiz öğretim elemanı veya akademik dönem.')
            except Exception as e:
                messages.error(request, f'Hata oluştu: {str(e)}')
    
    # Form için veriler
    instructors = Instructor.objects.filter(is_active=True).select_related('academic_unit').order_by('last_name', 'first_name')
    academic_periods = AcademicPeriod.objects.filter(is_current=True).order_by('-year', '-semester')
    
    context = {
        'program': program,
        'course': course,
        'section': section,
        'instructors': instructors,
        'academic_periods': academic_periods,
        'user_permission': permission,
        'is_edit': True,
    }
    
    return render(request, 'accounts/section_form.html', context)


@login_required
def user_section_delete(request, program_id, course_id, section_id):
    """
    Şube silme
    """
    program = get_object_or_404(Program, id=program_id)
    course = get_object_or_404(Course, id=course_id, program=program)
    section = get_object_or_404(CourseSection, id=section_id, course=course)
    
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
        section_name = section.section_name
        section.delete()
        messages.success(request, f'✅ "{section_name}" şubesi başarıyla silindi.')
        return redirect('accounts:user_course_detail', program_id=program.id, course_id=course.id)
    
    # Şubeye bağlı ders programı var mı kontrol et
    from apps.schedule.models import Schedule
    schedule_count = Schedule.objects.filter(course_section=section).count()
    
    context = {
        'program': program,
        'course': course,
        'section': section,
        'schedule_count': schedule_count,
        'user_permission': permission,
    }
    
    return render(request, 'accounts/section_delete_confirm.html', context)