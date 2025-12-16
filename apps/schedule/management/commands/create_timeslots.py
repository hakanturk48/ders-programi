"""
Zaman dilimlerini oluşturan management command
Kullanım: python manage.py create_timeslots
"""
from datetime import time
from django.core.management.base import BaseCommand
from apps.schedule.models import TimeSlot


class Command(BaseCommand):
    help = 'Standart zaman dilimlerini oluşturur (50 dk ders + 10 dk ara)'
    
    def add_arguments(self, parser):
        # --clear parametresi: Önce mevcut zaman dilimlerini sil
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Mevcut zaman dilimlerini temizle',
        )
    
    def handle(self, *args, **options):
        # Mevcut zaman dilimlerini temizle (eğer --clear parametresi varsa)
        if options['clear']:
            deleted_count = TimeSlot.objects.all().count()
            TimeSlot.objects.all().delete()
            self.stdout.write(
                self.style.WARNING(f'✓ {deleted_count} mevcut zaman dilimi silindi')
            )
        
        # Günler
        gunler = [
            ('PAZARTESI', 'Pazartesi'),
            ('SALI', 'Salı'),
            ('CARSAMBA', 'Çarşamba'),
            ('PERSEMBE', 'Perşembe'),
            ('CUMA', 'Cuma'),
        ]
        
        # Saat aralıkları (50 dakika ders + 10 dakika ara)
        # Başlangıç: 08:30, 09:30, 10:30, ...
        # Bitiş: 09:20, 10:20, 11:20, ...
        saat_baslangic = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]
        
        slot_order = 1
        created_count = 0
        
        self.stdout.write('Zaman dilimleri oluşturuluyor...\n')
        
        for gun_code, gun_display in gunler:
            self.stdout.write(f'\n{gun_display}:')
            
            for saat in saat_baslangic:
                # Başlangıç: XX:30
                baslangic = time(saat, 30)
                # Bitiş: (XX+1):20
                bitis_saat = saat + 1
                bitis = time(bitis_saat, 20)
                
                # Zaman dilimini oluştur (eğer yoksa)
                timeslot, created = TimeSlot.objects.get_or_create(
                    day=gun_code,
                    start_time=baslangic,
                    end_time=bitis,
                    defaults={
                        'slot_order': slot_order,
                        'is_active': True
                    }
                )
                
                if created:
                    created_count += 1
                    self.stdout.write(
                        f'  ✓ {baslangic.strftime("%H:%M")}-{bitis.strftime("%H:%M")}'
                    )
                else:
                    self.stdout.write(
                        f'  - {baslangic.strftime("%H:%M")}-{bitis.strftime("%H:%M")} (zaten var)'
                    )
                
                slot_order += 1
        
        # Özet
        self.stdout.write('\n' + '='*50)
        self.stdout.write(
            self.style.SUCCESS(f'\n✅ İşlem tamamlandı!')
        )
        self.stdout.write(f'  • Oluşturulan: {created_count} zaman dilimi')
        self.stdout.write(f'  • Toplam: {TimeSlot.objects.count()} zaman dilimi')
        self.stdout.write(f'  • Günler: {len(gunler)} gün')
        self.stdout.write(f'  • Saat aralıkları: {len(saat_baslangic)} saat')
        self.stdout.write('='*50 + '\n')