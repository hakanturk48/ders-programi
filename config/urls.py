"""
URL Configuration for Ders Programı Yönetim Sistemi
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect


# Ana sayfa yönlendirmesi
def home_redirect(request):
    """Ana sayfa - giriş yapmışsa dashboard'a, yapmamışsa login'e yönlendir"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    else:
        return redirect('accounts:login')


urlpatterns = [
    # Ana sayfa
    path('', home_redirect, name='home'),
    
    # Django Admin
    path('admin/', admin.site.urls),
    
    # Smart Selects (ilişkili dropdown'lar için)
    path('chaining/', include('smart_selects.urls')),
    
    # ✅ Kullanıcı hesap işlemleri (giriş, kayıt, çıkış, dashboard)
    path('accounts/', include('apps.accounts.urls')),  # ✅ GÜNCELLENDÄ° (hesap → accounts)
    
    # Akademik yapı yönetimi (kampüs, birim, program)
    path('akademik/', include('apps.academic.urls')),
    
    # Kaynaklar (derslik, öğretim elemanı)
    path('kaynaklar/', include('apps.resources.urls')),
    
    # Dersler ve şubeler
    path('dersler/', include('apps.courses.urls')),
    
    # Ders programı (ana modül)
    path('program/', include('apps.schedule.urls')),

    path('reports/', include('apps.reports.urls')),
]

# Geliştirme ortamında media dosyalarını servis et
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)