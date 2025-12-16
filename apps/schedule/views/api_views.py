"""
Schedule API views - Form Data ile genişletilmiş
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from datetime import datetime, timedelta

from apps.schedule.models import Schedule
from apps.schedule.serializers import (
    ScheduleSerializer, 
    ScheduleMoveSerializer,
    ScheduleCreateSerializer
)
from apps.schedule.utils.conflict_checker import check_schedule_conflict
from apps.courses.models import CourseSection, AcademicPeriod
from apps.resources.models import Campus, Building, Classroom
from apps.academic.models import AcademicUnit, Program


# Sabit saat listeleri
START_TIME_CHOICES = [
    '08:30', '09:30', '10:30', '11:30', '12:30', '13:30', '14:30',
    '15:30', '16:30', '17:30', '18:30', '19:30', '20:30', '21:30', '22:30'
]

END_TIME_CHOICES = [
    '09:20', '10:20', '11:20', '12:20', '13:20', '14:20', '15:20',
    '16:20', '17:20', '18:20', '19:20', '20:20', '21:20', '22:20', '23:20'
]


def calculate_duration_minutes(start_time, end_time):
    """Saat farkını dakika olarak hesapla"""
    # TimeField objesi ise strftime kullan
    if hasattr(start_time, 'strftime'):
        start_str = start_time.strftime('%H:%M')
        end_str = end_time.strftime('%H:%M')
    else:
        start_str = start_time
        end_str = end_time
    
    start = datetime.strptime(start_str, '%H:%M')
    end = datetime.strptime(end_str, '%H:%M')
    return int((end - start).total_seconds() / 60)


def calculate_new_end_time(start_time, duration_minutes):
    """Yeni bitiş saatini hesapla"""
    # TimeField objesi ise strftime kullan
    if hasattr(start_time, 'strftime'):
        start_str = start_time.strftime('%H:%M')
    else:
        start_str = start_time
    
    start = datetime.strptime(start_str, '%H:%M')
    end = start + timedelta(minutes=duration_minutes)
    return end.strftime('%H:%M')


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def schedule_list_api(request):
    """Ders programlarını listele"""
    program_id = request.query_params.get('program_id')
    period_id = request.query_params.get('academic_period_id')
    
    if not program_id or not period_id:
        return Response(
            {'error': 'program_id ve academic_period_id gerekli'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    schedules = Schedule.objects.filter(
        program_id=program_id,
        academic_period_id=period_id
    ).select_related(
        'course_section__course',
        'course_section__instructor',
        'classroom',
        'building',
        'campus'
    )
    
    serializer = ScheduleSerializer(schedules, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def schedule_move(request):
    """Ders programını taşı"""
    serializer = ScheduleMoveSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    schedule = get_object_or_404(Schedule, id=serializer.validated_data['schedule_id'])
    
    old_day = schedule.day
    old_start = schedule.start_time
    old_end = schedule.end_time
    
    original_duration = calculate_duration_minutes(old_start, old_end)
    new_start = serializer.validated_data['new_start_time']
    new_end = serializer.validated_data.get('new_end_time')
    
    if not new_end:
        new_end = calculate_new_end_time(new_start, original_duration)
    
    schedule.day = serializer.validated_data['new_day']
    schedule.start_time = new_start
    schedule.end_time = new_end
    
    has_conflict, conflict_message = check_schedule_conflict(schedule)
    
    if has_conflict:
        return Response({
            'success': False,
            'error': conflict_message,
            'old_day': old_day,
            'old_start_time': old_start,
            'old_end_time': old_end
        }, status=status.HTTP_409_CONFLICT)
    
    try:
        schedule.save()
        return Response({
            'success': True,
            'message': f'Ders programı başarıyla taşındı (Süre: {original_duration} dakika korundu)',
            'schedule': ScheduleSerializer(schedule).data
        })
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def schedule_create(request):
    """Yeni ders programı oluştur"""
    serializer = ScheduleCreateSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        schedule = serializer.save(created_by=request.user)
        return Response({
            'success': True,
            'message': 'Ders programı başarıyla oluşturuldu',
            'schedule': ScheduleSerializer(schedule).data
        }, status=status.HTTP_201_CREATED)
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def schedule_update(request, schedule_id):
    """Ders programını güncelle"""
    schedule = get_object_or_404(Schedule, id=schedule_id)
    
    serializer = ScheduleCreateSerializer(schedule, data=request.data, partial=True)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        schedule = serializer.save()
        return Response({
            'success': True,
            'message': 'Ders programı başarıyla güncellendi',
            'schedule': ScheduleSerializer(schedule).data
        })
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def schedule_delete(request, schedule_id):
    """Ders programını sil"""
    schedule = get_object_or_404(Schedule, id=schedule_id)
    
    try:
        schedule.delete()
        return Response({'success': True, 'message': 'Ders programı başarıyla silindi'})
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def conflict_check_api(request):
    """Çakışma kontrolü"""
    schedule_id = request.data.get('schedule_id')
    new_day = request.data.get('new_day')
    new_start_time = request.data.get('new_start_time')
    new_end_time = request.data.get('new_end_time')
    
    if not all([schedule_id, new_day, new_start_time, new_end_time]):
        return Response({'error': 'Tüm alanlar gerekli'}, status=status.HTTP_400_BAD_REQUEST)
    
    schedule = get_object_or_404(Schedule, id=schedule_id)
    
    original_day = schedule.day
    original_start = schedule.start_time
    original_end = schedule.end_time
    
    schedule.day = new_day
    schedule.start_time = new_start_time
    schedule.end_time = new_end_time
    
    has_conflict, conflict_message = check_schedule_conflict(schedule)
    
    schedule.day = original_day
    schedule.start_time = original_start
    schedule.end_time = original_end
    
    return Response({'has_conflict': has_conflict, 'message': conflict_message})


# ============================================
# YENİ: FORM DATA API ENDPOINTS
# ============================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_form_data(request):
    """Form için tüm dropdown verilerini getir"""
    program_id = request.query_params.get('program_id')
    period_id = request.query_params.get('period_id')
    
    if not program_id or not period_id:
        return Response({'error': 'program_id ve period_id gerekli'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Ders şubeleri
    course_sections = CourseSection.objects.filter(
        course__program_id=program_id,
        academic_period_id=period_id,
        is_active=True
    ).select_related('course', 'instructor', 'section_name').order_by('course__code', 'section_name__name')
    
    # Kampüsler
    campuses = Campus.objects.filter(is_active=True).order_by('name')
    
    # Binalar (tümü)
    buildings = Building.objects.filter(is_active=True).select_related('campus').order_by('campus__name', 'name')
    
    # Derslikler (tümü)
    classrooms = Classroom.objects.filter(is_active=True).select_related('building', 'building__campus').order_by('building__name', 'name')
    
    return Response({
        'course_sections': [
            {
                'id': cs.id,
                'code': cs.course.code,
                'name': cs.course.name,
                'section': cs.section_name.name,
                'instructor': cs.instructor.get_full_name(),
                'display': f"{cs.course.code} - {cs.course.name} - Şube {cs.section_name.name} ({cs.instructor.get_short_name()})"
            }
            for cs in course_sections
        ],
        'campuses': [{'id': c.id, 'name': c.name} for c in campuses],
        'buildings': [{'id': b.id, 'name': b.name, 'campus_id': b.campus.id} for b in buildings],
        'classrooms': [{'id': c.id, 'name': c.name, 'building_id': c.building.id} for c in classrooms],
        'days': [{'value': day[0], 'label': day[1]} for day in Schedule.DAY_CHOICES],
        'start_times': [{'value': t, 'label': t} for t in START_TIME_CHOICES],
        'end_times': [{'value': t, 'label': t} for t in END_TIME_CHOICES],
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_schedule_detail(request, schedule_id):
    """Belirli bir ders programının detayını getir"""
    schedule = get_object_or_404(Schedule, id=schedule_id)
    
    # TimeField'ları string'e çevir
    start_time_str = schedule.start_time.strftime('%H:%M') if schedule.start_time else None
    end_time_str = schedule.end_time.strftime('%H:%M') if schedule.end_time else None
    
    return Response({
        'id': schedule.id,
        'academic_unit': schedule.academic_unit.id,
        'program': schedule.program.id,
        'course_section': schedule.course_section.id,
        'academic_period': schedule.academic_period.id,
        'day': schedule.day,
        'start_time': start_time_str,
        'end_time': end_time_str,
        'campus': schedule.campus.id,
        'building': schedule.building.id,
        'classroom': schedule.classroom.id,
    })