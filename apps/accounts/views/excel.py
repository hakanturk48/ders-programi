"""
Excel Upload View - Kullanıcı İçin
Toplu ders programı yükleme + Template download
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from apps.academic.models import Program
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment


@login_required
def excel_upload_view(request, program_id):
    """
    Excel'den toplu ders programı yükleme
    NOT: Bu basit Excel yükleme. Tam özellikli için bulk_upload kullanın.
    """
    program = get_object_or_404(Program, id=program_id)
    
    # YETKİ KONTROLÜ
    from apps.accounts.models import UserProgramPermission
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
    
    if request.method == 'POST' and request.FILES.get('excel_file'):
        excel_file = request.FILES['excel_file']
        
        # Basit placeholder - Gerçek yükleme için bulk_upload kullan
        messages.info(
            request,
            'Excel yükleme için lütfen "Excel ile Toplu Ders Yükle" özelliğini kullanın.'
        )
        return redirect('accounts:bulk_upload')
    
    context = {
        'program': program,
        'user_permission': permission,
    }
    
    return render(request, 'accounts/excel_upload.html', context)


@login_required
def excel_template_download(request, program_id):
    """
    Excel şablonu indir
    """
    program = get_object_or_404(Program, id=program_id)
    
    # YETKİ KONTROLÜ
    if not request.user.can_edit_program(program):
        messages.error(request, 'Erişim yetkiniz yok.')
        return redirect('accounts:dashboard')
    
    # Excel oluştur
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Ders Programı"
    
    # Header
    headers = [
        'Ders Kodu', 'Ders Adı', 'Teorik (T)', 'Uygulama (U)', 
        'Kredi (K)', 'AKTS', 'Şube', 'Dönem/Yarıyıl',
        'Z/S (Zorunlu/Seçmeli)', 'Ders Yükü Sıfırlanacak mı?', 'Uzaktan Eğitim mi?'
    ]
    
    # Header stili
    header_fill = PatternFill(start_color="417690", end_color="417690", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    # Örnek veri
    example_data = [
        ['ATA101', 'Atatürk İlkeleri ve İnkılap Tarihi I', '2', '0', '2', '2', 'A', '1', 'Z', 'Hayır', 'Hayır'],
        ['TBT201', 'Temel Bilgi Teknolojisi Kullanımı', '2', '1', '3', '3', 'B', '2', 'Z', 'Evet', 'Hayır'],
    ]
    
    for row_num, row_data in enumerate(example_data, 2):
        for col_num, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_num, column=col_num)
            cell.value = value
            cell.alignment = Alignment(horizontal="center")
    
    # Sütun genişlikleri
    column_widths = [12, 35, 12, 12, 12, 8, 8, 15, 20, 25, 20]
    for col_num, width in enumerate(column_widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col_num)].width = width
    
    # Response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=ders_programi_sablonu_{program.code}.xlsx'
    
    wb.save(response)
    return response