import base64
import io
import logging

import pyotp
import qrcode
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.views import (
    LoginView, PasswordChangeView, PasswordResetConfirmView,
)
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.http import urlsafe_base64_decode
from django.views.generic import CreateView
from django.views.generic.edit import UpdateView

from .forms import ProfileForm, UserCreationFormWithEmail
from .models import Profile
from .utils import enviar_verificacion, notificar_cambio_password

User = get_user_model()
logger = logging.getLogger(__name__)

MAX_OTP_INTENTOS = 5


def get_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile


# ---------- Registro y verificación por correo ----------

class RegisterView(CreateView):
    form_class = UserCreationFormWithEmail
    template_name = 'resgistration/register.html'

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False  # no puede entrar hasta verificar el correo
        user.save()
        try:
            enviar_verificacion(self.request, user)
        except Exception:
            logger.exception('No se pudo enviar el correo de verificación')
            user.delete()
            form.add_error(None, 'No pudimos enviar el correo de verificación. Inténtalo de nuevo más tarde.')
            return self.form_invalid(form)
        return render(self.request, 'resgistration/verify_sent.html', {'email': user.email})


def activate(request, uidb64, token):
    try:
        user = User.objects.get(pk=urlsafe_base64_decode(uidb64).decode())
    except (User.DoesNotExist, ValueError, TypeError, OverflowError):
        user = None
    if user and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        return redirect(reverse('login') + '?verified')
    return render(request, 'resgistration/verify_fail.html')


# ---------- Login con Google Authenticator ----------

class LoginConOTP(LoginView):
    def form_valid(self, form):
        user = form.get_user()
        if get_profile(user).otp_enabled:
            # Aún no inicia sesión: primero debe pasar el código de Authenticator
            self.request.session['otp_user_id'] = user.pk
            self.request.session['otp_next'] = self.get_success_url()
            self.request.session['otp_intentos'] = 0
            return redirect('otp_verify')
        return super().form_valid(form)


def _limpiar_otp_sesion(request):
    for key in ('otp_user_id', 'otp_next', 'otp_intentos'):
        request.session.pop(key, None)


def otp_verify(request):
    uid = request.session.get('otp_user_id')
    if not uid:
        return redirect('login')
    user = get_object_or_404(User, pk=uid, is_active=True)
    profile = get_profile(user)

    if request.method == 'POST':
        intentos = request.session.get('otp_intentos', 0) + 1
        request.session['otp_intentos'] = intentos
        code = request.POST.get('code', '').strip()
        if profile.otp_secret and pyotp.TOTP(profile.otp_secret).verify(code, valid_window=1):
            next_url = request.session.get('otp_next') or settings.LOGIN_REDIRECT_URL
            _limpiar_otp_sesion(request)
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect(next_url)
        if intentos >= MAX_OTP_INTENTOS:
            _limpiar_otp_sesion(request)
            return redirect('login')
        messages.error(request, 'Código incorrecto o vencido.')
    return render(request, 'resgistration/otp_verify.html')


@login_required
def otp_setup(request):
    profile = get_profile(request.user)
    if profile.otp_enabled:
        messages.info(request, 'Google Authenticator ya está activo en tu cuenta.')
        return redirect('profile')

    if not profile.otp_secret:
        profile.otp_secret = pyotp.random_base32()
        profile.save()
    totp = pyotp.TOTP(profile.otp_secret)

    if request.method == 'POST':
        if totp.verify(request.POST.get('code', '').strip(), valid_window=1):
            profile.otp_enabled = True
            profile.save()
            messages.success(request, 'Google Authenticator activado correctamente.')
            return redirect('profile')
        messages.error(request, 'Código incorrecto, inténtalo de nuevo.')

    uri = totp.provisioning_uri(name=request.user.email or request.user.username, issuer_name='WebPlayground')
    buf = io.BytesIO()
    qrcode.make(uri).save(buf, format='PNG')
    qr = base64.b64encode(buf.getvalue()).decode()
    return render(request, 'resgistration/otp_setup.html', {'qr': qr, 'secret': profile.otp_secret})


# ---------- Contraseñas con aviso por correo ----------

class PasswordResetConfirmNotify(PasswordResetConfirmView):
    def form_valid(self, form):
        response = super().form_valid(form)
        notificar_cambio_password(form.user)
        return response


class PasswordChangeNotify(PasswordChangeView):
    def form_valid(self, form):
        response = super().form_valid(form)
        notificar_cambio_password(form.user)
        return response


# ---------- Perfil ----------

class ProfileUpdate(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    success_url = reverse_lazy('profile')
    template_name = 'resgistration/profile.html'

    def get_object(self, queryset=None):
        # Crea el perfil la primera vez que el usuario entra
        return get_profile(self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'Perfil actualizado correctamente.')
        return super().form_valid(form)
