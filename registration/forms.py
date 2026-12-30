from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile


class UserCreationFormWithEmail(UserCreationForm):
    email = forms.EmailField(
        required=True,
        help_text="Requerido. Debe ser un correo electrónico único."
    )
    phone = forms.CharField(
        max_length=20,
        required=True,
        label="Teléfono"
    )
    address = forms.CharField(
        max_length=255,
        required=True,
        label="Dirección"
    )

    class Meta:
        model = User
        fields = ("username", "email", "phone", "address")

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Este correo electrónico ya está registrado, prueba con otro.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.is_active = False  # Se activará al verificar el código enviado al correo
        if commit:
            user.save()
            Profile.objects.update_or_create(
                user=user,
                defaults={
                    "address": self.cleaned_data["address"].strip(),
                    "phone": self.cleaned_data["phone"].strip(),
                }
            )
        return user


class VerifyCodeForm(forms.Form):
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={
            'class': 'form-control mb-3',
            'placeholder': 'Correo electrónico registrado'
        })
    )
    code = forms.CharField(
        max_length=6,
        min_length=6,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control mb-3 text-center font-weight-bold',
            'placeholder': 'Código de 6 dígitos',
            'maxlength': '6',
            'autocomplete': 'off'
        })
    )