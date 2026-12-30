import random
from django import forms
from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib.auth.views import PasswordChangeView
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView
from .forms import UserCreationFormWithEmail, VerifyCodeForm
from .models import Profile


def _generate_code():
    return f"{random.randint(100000, 999999)}"


class SignUpView(CreateView):
    form_class = UserCreationFormWithEmail
    template_name = 'registration/signup.html'

    def get_success_url(self):
        return reverse_lazy('verify_email')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['username'].widget = forms.TextInput(
            attrs={'class': 'form-control mb-2', 'placeholder': 'Nombre de usuario'}
        )
        form.fields['email'].widget = forms.EmailInput(
            attrs={'class': 'form-control mb-2', 'placeholder': 'Dirección de correo electrónico'}
        )
        form.fields['phone'].widget = forms.TextInput(
            attrs={'class': 'form-control mb-2', 'placeholder': 'Teléfono (ej. 0991234567)'}
        )
        form.fields['address'].widget = forms.TextInput(
            attrs={'class': 'form-control mb-2', 'placeholder': 'Dirección domiciliaria'}
        )
        form.fields['password1'].widget = forms.PasswordInput(
            attrs={'class': 'form-control mb-2', 'placeholder': 'Contraseña'}
        )
        form.fields['password2'].widget = forms.PasswordInput(
            attrs={'class': 'form-control mb-2', 'placeholder': 'Repite la contraseña'}
        )
        return form

    def form_valid(self, form):
        user = form.save()
        code = _generate_code()
        profile, _ = Profile.objects.get_or_create(
            user=user,
            defaults={'address': form.cleaned_data['address'], 'phone': form.cleaned_data['phone']}
        )
        profile.verification_code = code
        profile.save()

        send_mail(
            subject="Código de verificación de cuenta - Web Playground",
            message=(
                f"Hola {user.username},\n\n"
                f"Tu código de verificación para activar tu cuenta es: {code}\n\n"
                f"Ingrésalo en la página para completar tu registro."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        self.request.session['pending_verify_user_id'] = user.id
        return redirect(self.get_success_url())


class VerifyEmailView(View):
    template_name = 'registration/verify_email.html'

    def _get_pending_user(self, request, email=None):
        user_id = request.session.get('pending_verify_user_id')
        if user_id:
            return User.objects.filter(id=user_id, is_active=False).first()
        if email:
            return User.objects.filter(email__iexact=email.strip(), is_active=False).first()
        return None

    def get(self, request):
        pending_user = self._get_pending_user(request)
        if request.GET.get('resend') == '1' and pending_user:
            code = _generate_code()
            profile, _ = Profile.objects.get_or_create(
                user=pending_user,
                defaults={'address': '', 'phone': ''}
            )
            profile.verification_code = code
            profile.save()
            send_mail(
                subject="Nuevo código de verificación - Web Playground",
                message=f"Tu nuevo código de verificación es: {code}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[pending_user.email],
                fail_silently=False,
            )
            return render(request, self.template_name, {
                'form': VerifyCodeForm(),
                'pending_user': pending_user,
                'resent': True,
            })

        return render(request, self.template_name, {
            'form': VerifyCodeForm(),
            'pending_user': pending_user,
        })

    def post(self, request):
        form = VerifyCodeForm(request.POST)
        pending_user = self._get_pending_user(request, request.POST.get('email'))

        if form.is_valid():
            code = form.cleaned_data['code'].strip()
            if not pending_user:
                form.add_error(None, "No se encontró una cuenta pendiente de verificación con ese correo.")
            else:
                profile = getattr(pending_user, 'profile', None)
                if profile and profile.verification_code == code:
                    pending_user.is_active = True
                    pending_user.save()
                    profile.verification_code = ''
                    profile.save()
                    request.session.pop('pending_verify_user_id', None)
                    return redirect(str(reverse_lazy('login')) + '?verified')
                else:
                    form.add_error('code', "El código ingresado es incorrecto.")

        return render(request, self.template_name, {
            'form': form,
            'pending_user': pending_user,
        })


class CustomPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'registration/password_change_form.html'
    verify_template_name = 'registration/password_change_verify.html'
    success_url = reverse_lazy('password_change_done')

    def _send_verification_code(self, request):
        code = _generate_code()
        request.session['pwd_change_code'] = code
        send_mail(
            subject="Código de seguridad para cambio de contraseña - Web Playground",
            message=(
                f"Hola {request.user.username},\n\n"
                f"Has solicitado cambiar tu contraseña. Tu código de verificación es: {code}\n\n"
                f"Si no fuiste tú, ignora este mensaje."
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[request.user.email],
            fail_silently=False,
        )

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        # Si aún no ha verificado su correo en esta sesión para cambiar la clave
        if not request.session.get('pwd_change_verified'):
            if not request.user.email:
                return render(request, self.verify_template_name, {
                    'no_email': True
                })

            if request.method == 'POST' and 'verify_step' in request.POST:
                entered_code = request.POST.get('code', '').strip()
                expected_code = request.session.get('pwd_change_code')
                if expected_code and entered_code == expected_code:
                    request.session['pwd_change_verified'] = True
                    request.session.pop('pwd_change_code', None)
                    return redirect('password_change')
                return render(request, self.verify_template_name, {
                    'error': 'El código de verificación es incorrecto. Revisa tu correo.',
                    'email': request.user.email,
                })

            if 'pwd_change_code' not in request.session or request.GET.get('resend') == '1':
                self._send_verification_code(request)

            return render(request, self.verify_template_name, {
                'email': request.user.email,
                'resent': request.GET.get('resend') == '1',
            })

        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        # Limpia la verificación para exigir un código nuevo en futuros cambios
        self.request.session.pop('pwd_change_verified', None)
        return response