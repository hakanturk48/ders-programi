"""
Schedule app serializers - Çakışma kontrolü düzeltilmiş
"""
from rest_framework import serializers
from .models import Schedule
from apps.courses.models import CourseSection
from apps.resources.models import Classroom


class ScheduleSerializer(serializers.ModelSerializer):
    """Ders programı serializer"""
    
    course_code = serializers.CharField(source='course_section.course.code', read_only=True)
    course_name = serializers.CharField(source='course_section.course.name', read_only=True)
    section_name = serializers.CharField(source='course_section.section_name', read_only=True)
    instructor_name = serializers.CharField(source='course_section.instructor.get_full_name', read_only=True)
    instructor_short = serializers.CharField(source='course_section.instructor.get_short_name', read_only=True)
    classroom_name = serializers.CharField(source='classroom.name', read_only=True)
    building_name = serializers.CharField(source='building.name', read_only=True)
    campus_name = serializers.CharField(source='campus.name', read_only=True)
    course_type = serializers.CharField(source='course_section.course.get_course_type_display', read_only=True)
    reset_load = serializers.BooleanField(source='course_section.reset_load', read_only=True)
    is_online = serializers.BooleanField(source='course_section.is_online', read_only=True)
    semester = serializers.IntegerField(source='course_section.course.semester', read_only=True)
    
    # Saat gösterimleri (TimeField - string format)
    start_time_display = serializers.SerializerMethodField()
    end_time_display = serializers.SerializerMethodField()
    
    def get_start_time_display(self, obj):
        """HH:MM formatında başlama saati"""
        return obj.start_time.strftime('%H:%M') if obj.start_time else None
    
    def get_end_time_display(self, obj):
        """HH:MM formatında bitiş saati"""
        return obj.end_time.strftime('%H:%M') if obj.end_time else None
    
    class Meta:
        model = Schedule
        fields = [
            'id',
            'course_section',
            'academic_period',
            'day',
            'start_time',
            'end_time',
            'start_time_display',
            'end_time_display',
            'classroom',
            'building',
            'campus',
            'course_code',
            'course_name',
            'section_name',
            'instructor_name',
            'instructor_short',
            'classroom_name',
            'building_name',
            'campus_name',
            'course_type',
            'reset_load',
            'is_online',
            'semester',
        ]
        read_only_fields = ['id']


class ScheduleMoveSerializer(serializers.Serializer):
    """Ders programı taşıma serializer"""
    
    schedule_id = serializers.IntegerField()
    new_day = serializers.ChoiceField(choices=Schedule.DAY_CHOICES)
    new_start_time = serializers.TimeField()  # TimeField olarak değişti
    new_end_time = serializers.TimeField(required=False)  # TimeField olarak değişti
    
    def validate_schedule_id(self, value):
        """Schedule ID'nin geçerli olduğunu kontrol et"""
        if not Schedule.objects.filter(id=value).exists():
            raise serializers.ValidationError("Ders programı bulunamadı.")
        return value
    
    def validate(self, data):
        """Bitiş saatinin başlangıçtan sonra olduğunu kontrol et"""
        if data.get('new_end_time') and data.get('new_start_time'):
            if data['new_end_time'] <= data['new_start_time']:
                raise serializers.ValidationError("Bitiş saati başlangıç saatinden sonra olmalıdır.")
        return data


class ScheduleCreateSerializer(serializers.ModelSerializer):
    """Yeni ders programı oluşturma/güncelleme serializer"""
    
    class Meta:
        model = Schedule
        fields = [
            'academic_unit',
            'program',
            'course_section',
            'academic_period',
            'day',
            'start_time',
            'end_time',
            'campus',
            'building',
            'classroom',
        ]
    
    def validate(self, data):
        """
        Çakışma kontrolü
        
        ✅ YENİ KAYIT (POST): Tüm derslerle çakışma kontrolü
        ✅ GÜNCELLEME (PUT): Kendi ID'si hariç çakışma kontrolü
        """
        from .utils.conflict_checker import check_schedule_conflict
        
        # Geçici Schedule objesi oluştur
        temp_schedule = Schedule(**data)
        
        # Eğer güncelleme işlemiyse (self.instance varsa), ID'yi aktar
        if self.instance:
            temp_schedule.id = self.instance.id
            temp_schedule.pk = self.instance.pk
        
        # Çakışma kontrolü
        has_conflict, conflict_message = check_schedule_conflict(temp_schedule)
        
        if has_conflict:
            raise serializers.ValidationError({
                'non_field_errors': [conflict_message]
            })
        
        return data