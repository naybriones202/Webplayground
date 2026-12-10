from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm, PasswordResetForm, SetPasswordForm, UserCreationForm,
)
from django.contrib.auth.models import User

from .models import Profile


class BootstrapMixin:
    """Añade las clases de Bootstrap a todos los campos del formulario."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            kind = getattr(field.widget, 'input_type', '')
            if kind == 'checkbox':
                css = 'form-check-input'
            elif kind == 'file':
                css = 'form-control-file'
            else:
                css = 'form-control'
            field.widget.attrs['class'] = (field.widget.attrs.get('class', '') + ' ' + css).strip()


class LoginForm(BootstrapMixin, AuthenticationForm):
    def clean(self):
        # Si la cuenta existe pero aún no se verificó el correo, lo avisamos
        # (en vez del mensaje genérico de usuario/contraseña incorrectos).
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')
        if username and password:
            user = User.objects.filter(username=username).first()
            if user and not user.is_active and user.check_password(password):
                raise forms.ValidationError(
                    'Tu cuenta está inactiva o aún no verificada. '
                    'Revisa tu correo y abre el enlace de verificación.',
                    code='inactive',
                )
        return super().clean()


class UserCreationFormWithEmail(BootstrapMixin, UserCreationForm):
    """Registro con email obligatorio y único."""
    email = forms.EmailField(
        required=True,
        max_length=254,
        help_text='Requerido, 254 caracteres como máximo y debe ser válido.',
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('El email ya está registrado, prueba con otro.')
        return email


class ProfileForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['avatar', 'bio', 'link', 'direccion', 'telefono']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Biografía'}),
            'link': forms.URLInput(attrs={'placeholder': 'Enlace'}),
            'direccion': forms.TextInput(attrs={'placeholder': 'Dirección'}),
            'telefono': forms.TextInput(attrs={'placeholder': 'Solo números, ej. +593987654321'}),
        }


class StyledPasswordResetForm(BootstrapMixin, PasswordResetForm):
    pass


class StyledSetPasswordForm(BootstrapMixin, SetPasswordForm):
    pass
