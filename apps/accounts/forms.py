"""
Accounts app forms
Kullanıcı kayıt ve giriş formları
"""
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import CustomUser, UserProgramPermission


class UserRegistrationForm(forms.ModelForm):
    """
    Kullanıcı kayıt formu
    Email, şifre, kişisel bilgiler, akademik birim ve programlar
    """
    
    password1 = forms.CharField(
        label='Şifre',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Şifrenizi girin'
        })
    )
    password2 = forms.CharField(
        label='Şifre (Tekrar)',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Şifrenizi tekrar girin'
        })
    )
    
    # ✅ Unvan - Öğretim elemanı modelinden gelecek
    title = forms.ChoiceField(
        label='Unvan',
        choices=[('', '---------')],  # Boş seçenek
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        required=False
    )
    
    # ✅ Program (eski Bölüm) - Akademik birime göre filtrelenecek
    program = forms.ModelChoiceField(
        queryset=None,  # View'da dinamik olarak ayarlanacak
        label='Program',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'id_program'
        }),
        required=False,
        help_text='Akademik birim seçtikten sonra program seçebilirsiniz'
    )
    
    # Program seçimi (çoklu) - Akademik birime göre filtrelenecek
    programs = forms.ModelMultipleChoiceField(
        queryset=None,  # View'da ayarlanacak
        label='Sorumlu Olmak İstediğim Programlar',
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input'
        }),
        required=True,
        help_text='Ders programını düzenleyeceğiniz programları seçin (birden fazla seçebilirsiniz)'
    )
    
    class Meta:
        model = CustomUser
        fields = ['email', 'first_name', 'last_name', 'phone', 'title', 
                  'academic_unit', 'program', 'role']
        widgets = {
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'ornek@universite.edu.tr'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Adınız'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Soyadınız'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '0532 123 45 67'
            }),
            'academic_unit': forms.Select(attrs={
                'class': 'form-control',
                'id': 'id_academic_unit',
                'onchange': 'updatePrograms()'  # JavaScript ile programları güncelle
            }),
            'role': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
        labels = {
            'email': 'Email Adresi',
            'first_name': 'Ad',
            'last_name': 'Soyad',
            'phone': 'Telefon',
            'academic_unit': 'Akademik Birim',
            'role': 'Rol',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # ✅ Standart unvan listesi
        title_choices = [
            ('', '---------'),
            ('Prof. Dr.', 'Prof. Dr.'),
            ('Doç. Dr.', 'Doç. Dr.'),
            ('Dr. Öğr. Üyesi', 'Dr. Öğr. Üyesi'),
            ('Öğr. Gör.', 'Öğr. Gör.'),
            ('Öğr. Gör. Dr.', 'Öğr. Gör. Dr.'),
            ('Araş. Gör.', 'Araş. Gör.'),
            ('Araş. Gör. Dr.', 'Araş. Gör. Dr.'),
            ('Uzman', 'Uzman'),
        ]
        
        self.fields['title'].choices = title_choices
        
        # Program queryset'ini ayarla (tüm programlar)
        from apps.academic.models import Program
        self.fields['program'].queryset = Program.objects.all().select_related('academic_unit')
        self.fields['programs'].queryset = Program.objects.all().select_related('academic_unit')
        
        # ✅ Akademik birim seçildiyse programları filtrele
        if 'academic_unit' in self.data:
            try:
                academic_unit_id = int(self.data.get('academic_unit'))
                self.fields['program'].queryset = Program.objects.filter(
                    academic_unit_id=academic_unit_id
                ).select_related('academic_unit')
                self.fields['programs'].queryset = Program.objects.filter(
                    academic_unit_id=academic_unit_id
                ).select_related('academic_unit')
            except (ValueError, TypeError):
                pass
        
        # Role choices'ı sınırla (admin olmasın)
        self.fields['role'].choices = [
            ('program_sorumlusu', 'Program Sorumlusu'),
            ('goruntuleyici', 'Görüntüleyici'),
        ]
        
        # ✅ department alanını kaldırdık (artık program var)
    
    def clean_password2(self):
        """Şifrelerin eşleştiğini kontrol et"""
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('Şifreler eşleşmiyor!')
        
        return password2
    
    def clean_email(self):
        """Email'in benzersiz olduğunu kontrol et"""
        email = self.cleaned_data.get('email')
        
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('Bu email adresi zaten kullanılıyor!')
        
        return email
    
    def save(self, commit=True):
        """Kullanıcıyı kaydet (onaysız)"""
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        user.is_approved = False  # Admin onayı bekliyor
        user.is_active = True  # Aktif ama onaysız
        
        # ✅ Program alanını department olarak kaydet
        program = self.cleaned_data.get('program')
        if program:
            user.department = program.name
        
        if commit:
            user.save()
            
            # Seçilen programlar için izin kayıtları oluştur
            programs = self.cleaned_data.get('programs')
            for program in programs:
                UserProgramPermission.objects.create(
                    user=user,
                    program=program,
                    can_view=True,
                    can_edit=True if user.role == 'program_sorumlusu' else False,
                    can_delete=True if user.role == 'program_sorumlusu' else False,
                    is_approved=False  # Admin onayı bekliyor
                )
        
        return user


class UserLoginForm(AuthenticationForm):
    """
    Kullanıcı giriş formu
    Django'nun AuthenticationForm'unu özelleştiriyoruz
    """
    
    username = forms.EmailField(
        label='Email Adresi',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email adresinizi girin',
            'autofocus': True
        })
    )
    
    password = forms.CharField(
        label='Şifre',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Şifrenizi girin'
        })
    )
    
    remember_me = forms.BooleanField(
        label='Beni Hatırla',
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )