from django import forms
from .models import Team, RegistrationCode, Player

class TeamRegistrationForm(forms.ModelForm):
    registration_code = forms.CharField(
        max_length=20,
        label="Código de Registro",
        help_text="Ingresa el código único proporcionado por los organizadores",
        widget=forms.TextInput(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Ej: A1B2C3D4'
        })
    )
    
    class Meta:
        model = Team
        fields = ['name', 'category', 'captain_name', 'captain_phone', 'captain_email', 'university', 'career']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Ej: Los Tigres'
            }),
            'category': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500'
            }),
            'captain_name': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Tu nombre completo'
            }),
            'captain_phone': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Ej: 999888777'
            }),
            'captain_email': forms.EmailInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'ejemplo@correo.com'
            }),
            'university': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Nombre de tu universidad'
            }),
            'career': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Tu carrera o especialidad'
            }),
        }
    
    def clean_registration_code(self):
        code = self.cleaned_data['registration_code'].strip().upper()
        
        # Verificar que el código existe y está disponible
        try:
            registration_code = RegistrationCode.objects.get(
                code=code, 
                is_used=False, 
                is_active=True
            )
        except RegistrationCode.DoesNotExist:
            raise forms.ValidationError("Código de registro inválido, ya utilizado o no activo.")
        
        return registration_code

class PlayerForm(forms.ModelForm):
    class Meta:
        model = Player
        fields = ['full_name', 'dni', 'phone', 'email']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Nombre completo del jugador'
            }),
            'dni': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'DNI o documento de identidad'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Teléfono del jugador'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                'placeholder': 'Correo electrónico'
            }),
        }
    
    # ELIMINAMOS los métodos __init__ y save personalizados