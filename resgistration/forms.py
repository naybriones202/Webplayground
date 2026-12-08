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
    pass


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
        fields = ['avatar', 'bio', 'link']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Biografía'}),
            'link': forms.URLInput(attrs={'placeholder': 'Enlace'}),
        }


class StyledPasswordResetForm(BootstrapMixin, PasswordResetForm):
    pass


class StyledSetPasswordForm(BootstrapMixin, SetPasswordForm):
    pass
