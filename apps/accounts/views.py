from django.shortcuts import render
"""
Accounts Views
Kullanıcı yönetimi view'ları
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy
from django.contrib.auth.views import (
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView
)

# Mevcut view'lar buraya eklenecek
# register_view, login_view, dashboard_view vs...


# ========================================
# ŞİFRE SIFIRLAMA VIEW'LARI
# ========================================

class CustomPasswordResetView(PasswordResetView):
    """Şifremi unuttum - Email gönderme"""
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.html'
    subject_template_name = 'accounts/password_reset_subject.txt'
    success_url = reverse_lazy('accounts:password_reset_done')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Şifremi Unuttum'
        return context


class CustomPasswordResetDoneView(PasswordResetDoneView):
    """Email gönderildi sayfası"""
    template_name = 'accounts/password_reset_done.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Email Gönderildi'
        return context


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    """Yeni şifre belirleme"""
    template_name = 'accounts/password_reset_confirm.html'
    success_url = reverse_lazy('accounts:password_reset_complete')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Yeni Şifre Belirle'
        return context


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    """Şifre başarıyla değiştirildi"""
    template_name = 'accounts/password_reset_complete.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Şifre Değiştirildi'
        return context
# Create your views here.
