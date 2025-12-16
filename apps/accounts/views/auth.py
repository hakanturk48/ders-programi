"""
Authentication views
Kullanıcı giriş/çıkış işlemleri
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from ..forms import UserLoginForm


def login_view(request):
    """
    Kullanıcı giriş sayfası
    """
    # Zaten giriş yapmışsa dashboard'a yönlendir
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        
        if form.is_valid():
            email = form.cleaned_data.get('username')  # username aslında email
            password = form.cleaned_data.get('password')
            remember_me = form.cleaned_data.get('remember_me', False)
            
            # Authenticate
            user = authenticate(request, username=email, password=password)
            
            if user is not None:
                # Onaylı mı kontrol et
                if not user.is_approved:
                    messages.warning(
                        request,
                        'Hesabınız henüz admin tarafından onaylanmamış. Lütfen onay bekleyin.'
                    )
                    return render(request, 'accounts/login.html', {'form': form})
                
                # Login
                login(request, user)
                
                # Remember me
                if not remember_me:
                    request.session.set_expiry(0)  # Tarayıcı kapanınca oturum bitsin
                
                # IP adresini kaydet
                user.last_login_ip = get_client_ip(request)
                user.save(update_fields=['last_login_ip'])
                
                # Başarı mesajı
                messages.success(request, f'Hoş geldiniz, {user.get_full_name()}!')
                
                # Redirect
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                else:
                    return redirect('accounts:dashboard')
            else:
                messages.error(request, 'Email veya şifre hatalı!')
    else:
        form = UserLoginForm()
    
    context = {
        'form': form,
        'page_title': 'Giriş Yap'
    }
    
    return render(request, 'accounts/login.html', context)


@login_required
def logout_view(request):
    """
    Kullanıcı çıkış işlemi
    """
    logout(request)
    messages.success(request, 'Başarıyla çıkış yaptınız.')
    return redirect('accounts:login')


def get_client_ip(request):
    """
    Kullanıcının IP adresini al
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip