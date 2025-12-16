"""
Courses app forms
"""
from django import forms
from .models import AcademicPeriod
from apps.academic.models import Program


class BulkCourseUploadForm(forms.Form):
    """Excel ile toplu ders yükleme formu"""
    
    program = forms.ModelChoiceField(
        queryset=Program.objects.filter(is_active=True).order_by('name'),
        label='Program',
        empty_label='--- Program Seçiniz ---',
        widget=forms.Select(attrs={
            'class': 'form-select',
            'style': 'width: 100%; padding: 12px; font-size: 14px;'
        })
    )
    
    academic_period = forms.ModelChoiceField(
        queryset=AcademicPeriod.objects.filter(is_current=True).order_by('-year', '-semester'),
        label='Akademik Dönem',
        empty_label='--- Akademik Dönem Seçiniz ---',
        widget=forms.Select(attrs={
            'class': 'form-select',
            'style': 'width: 100%; padding: 12px; font-size: 14px;'
        }),
        help_text='Sadece aktif akademik dönemler gösterilmektedir'
    )
    
    excel_file = forms.FileField(
        label='Excel Dosyası',
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': '.xlsx,.xls',
            'style': 'width: 100%; padding: 10px;'
        }),
        help_text='Sadece .xlsx veya .xls dosyaları yükleyebilirsiniz'
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Eğer aktif bir dönem varsa otomatik seç
        active_period = AcademicPeriod.objects.filter(is_current=True).first()
        if active_period:
            self.fields['academic_period'].initial = active_period
    
    def clean_excel_file(self):
        """Excel dosyası validasyonu"""
        excel_file = self.cleaned_data.get('excel_file')
        
        if excel_file:
            # Dosya uzantısını kontrol et
            if not excel_file.name.endswith(('.xlsx', '.xls')):
                raise forms.ValidationError(
                    'Sadece Excel dosyaları (.xlsx, .xls) yükleyebilirsiniz.'
                )
            
            # Dosya boyutunu kontrol et (max 10MB)
            if excel_file.size > 10 * 1024 * 1024:
                raise forms.ValidationError(
                    'Dosya boyutu 10MB\'dan küçük olmalıdır.'
                )
        
        return excel_file