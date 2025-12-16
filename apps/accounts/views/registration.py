"""
Registration views
Kullanıcı kayıt işlemleri
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from ..forms import UserRegistrationForm


def register_view(request):
    """
    Kullanıcı kayıt sayfası
    GET: Formu göster
    POST: Kayıt işlemini yap
    """
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        
        if form.is_valid():
            # Kullanıcıyı kaydet
            user = form.save()
            
            # Başarı mesajı
            messages.success(
                request, 
                f'Kayıt başvurunuz alındı! Admin onayından sonra giriş yapabilirsiniz.'
            )
            
            # TODO: Admin'e email gönder (sonraki aşamada)
            
            # Onay bekliyor sayfasına yönlendir
            return redirect('accounts:registration_pending')
    else:
        form = UserRegistrationForm()
    
    context = {
        'form': form,
        'page_title': 'Kullanıcı Kaydı'
    }
    
    return render(request, 'accounts/register.html', context)


def registration_pending_view(request):
    """
    "Başvurunuz alındı, onay bekleniyor" sayfası
    """
    context = {
        'page_title': 'Başvuru Alındı'
    }
    
    return render(request, 'accounts/registration_pending.html', context)