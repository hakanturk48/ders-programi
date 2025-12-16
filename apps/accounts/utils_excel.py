"""
Courses app utilities
Excel işleme fonksiyonları
"""
import openpyxl
from django.core.exceptions import ValidationError


def parse_excel_file(excel_file):
    """
    Excel dosyasını okur ve dictionary listesi döndürür
    Sütun sırasına bağımlı DEĞİL - başlık adından bulur
    
    Args:
        excel_file: Yüklenen Excel dosyası
        
    Returns:
        list: Her satır için dictionary içeren liste
        
    Raises:
        ValidationError: Excel okuma hatası veya geçersiz format
    """
    try:
        workbook = openpyxl.load_workbook(excel_file)
        sheet = workbook.active
        
        # İlk satırdan başlıkları oku
        headers = []
        for cell in sheet[1]:
            header_value = str(cell.value).strip().lower() if cell.value else ''
            headers.append(header_value)
        
        # Sütun eşleştirme sözlüğü (flexible matching)
        column_mapping = {
            'ders_kodu': ['dersin kodu', 'ders kodu', 'ders_kodu', 'kod', 'code'],
            'ders_adi': ['dersin adı', 'dersin adi', 'ders adı', 'ders_adi', 'ders', 'ad', 'name'],
            'ogretim_elemani': ['dersin sorumlu öğretim elemanı', 'sorumlu öğretim elemanı', 'öğretim elemanı', 'ogretim_elemani', 'hoca', 'instructor', 'sorumlu'],
            'ders_turu': ['z/s', 'zorunlu/seçmeli', 'zorunlu', 'ders_turu', 'tür', 'type'],
            'teorik': ['t', 'teorik', 'teori', 'theory'],
            'uygulama': ['u', 'uygulama', 'pratik', 'lab', 'practice'],
            'kredi': ['k', 'kredi', 'credit'],
            'akts': ['akts', 'ects'],
            'sube': ['şubeye ayrıldıysa kodu', 'şube/ye ayrıldıysa kodu', 'subeye ayrildiysa kodu', 'şube', 'sube', 'section', 'şubesi', 'şube kodu', 'sube kodu'],
            'donem': ['dönem/yarıyıl', 'dönemi/yarıyıl', 'donemi/yariyil', 'dönem', 'donem', 'yarıyıl', 'yariyil', 'semester'],
            'yuk_sifirla': ['ders yükü sıfırlanacak mı?', 'ders yükü sıfırlanacak mi?', 'ders yuku sifirlanacak mi?', 'yük sıfırla', 'yuk sifirla', 'yuk_sifirla', 'sıfırla', 'sifirla', 'ders yükü', 'ders yuku'],
            'uzaktan': ['uzaktan eğitim mi?', 'uzaktan egitim mi?', 'uzaktan eğitim', 'uzaktan egitim', 'uzaktan', 'online', 'uzaktan_egitim'],
        }
        
        # Her başlık için sütun indeksini bul
        column_indices = {}
        for key, possible_names in column_mapping.items():
            for idx, header in enumerate(headers):
                # Tam eşleşme kontrolü (önce)
                if header in possible_names:
                    column_indices[key] = idx
                    break
                # Kısmi eşleşme kontrolü (sonra)
                if not key in column_indices:
                    for name in possible_names:
                        if name in header:
                            column_indices[key] = idx
                            break
        
        # Zorunlu alanların kontrolü
        required_fields = ['ders_kodu', 'ders_adi', 'teorik', 'uygulama', 'kredi', 'akts', 'donem']
        missing_fields = []
        missing_field_names = {
            'ders_kodu': 'Ders Kodu',
            'ders_adi': 'Ders Adı',
            'teorik': 'Teorik (T)',
            'uygulama': 'Uygulama (U)',
            'kredi': 'Kredi (K)',
            'akts': 'AKTS',
            'donem': 'Dönem/Yarıyıl'
        }
        
        for field in required_fields:
            if field not in column_indices:
                missing_fields.append(missing_field_names.get(field, field))
        
        if missing_fields:
            raise ValidationError(
                f'Excel\'de gerekli sütunlar bulunamadı: {", ".join(missing_fields)}. '
                f'Bulunan başlıklar: {", ".join([h for h in headers if h])}'
            )
        
        # Veri satırlarını oku (2. satırdan başla)
        rows = []
        skipped_rows = []
        
        for row_num, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
            # Boş satırları atla
            if not any(row):
                continue
            
            # Hücre değerlerini al
            def get_value(key, default=''):
                idx = column_indices.get(key)
                if idx is not None and idx < len(row) and row[idx] is not None:
                    return str(row[idx]).strip()
                return default
            
            # Ders kodu kontrolü (boşsa atla)
            ders_kodu = get_value('ders_kodu')
            if not ders_kodu:
                skipped_rows.append(f"Satır {row_num}: Ders kodu boş")
                continue
            
            # Ders türünü belirle (Z -> Zorunlu, S -> Seçmeli)
            ders_turu_val = get_value('ders_turu', 'Z').upper()
            ders_turu = 'ZORUNLU' if 'Z' in ders_turu_val else 'SECMELI'
            
            # Değerleri dönüştür
            try:
                teorik = int(float(get_value('teorik', '0'))) if get_value('teorik') else 0
                uygulama = int(float(get_value('uygulama', '0'))) if get_value('uygulama') else 0
                kredi = int(float(get_value('kredi', '0'))) if get_value('kredi') else 0
                akts = int(float(get_value('akts', '0'))) if get_value('akts') else 0
                donem = int(float(get_value('donem', '1'))) if get_value('donem') else 1
            except (ValueError, TypeError) as e:
                skipped_rows.append(f"Satır {row_num}: Sayısal değer hatası - {str(e)}")
                continue
            
            # Ders adı kontrolü
            ders_adi = get_value('ders_adi')
            if not ders_adi:
                skipped_rows.append(f"Satır {row_num}: Ders adı boş")
                continue
            
            row_data = {
                'row_number': row_num,
                'course_code': ders_kodu,
                'course_name': ders_adi,
                'instructor_name': get_value('ogretim_elemani'),
                'course_type': ders_turu,
                'theory_hours': teorik,
                'practice_hours': uygulama,
                'credit': kredi,
                'ects': akts,
                'section_name': get_value('sube') if get_value('sube') and get_value('sube') not in ['-', ''] else 'A',  # Boş veya - ise varsayılan 'A'
                'semester': donem,
                'reset_load': get_value('yuk_sifirla', '').upper() in ['E', 'EVET', 'YES', 'TRUE', '1'],
                'is_online': get_value('uzaktan', '').upper() in ['E', 'EVET', 'YES', 'TRUE', '1'],
            }
            
            rows.append(row_data)
        
        if not rows:
            # Debug bilgisi ekle
            debug_info = f'Excel dosyasında geçerli veri bulunamadı. '
            debug_info += f'Toplam satır sayısı: {sheet.max_row}. '
            if skipped_rows:
                debug_info += f'Atlanan satırlar: {"; ".join(skipped_rows[:5])}. '
            debug_info += f'Bulunan başlıklar: {", ".join([h for h in headers if h])}. '
            debug_info += f'Eşleşen sütunlar: {", ".join(column_indices.keys())}'
            raise ValidationError(debug_info)
        
        return rows
    
    except ValidationError:
        raise
    except Exception as e:
        raise ValidationError(f'Excel dosyası okunamadı: {str(e)}')