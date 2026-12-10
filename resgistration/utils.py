import logging

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

logger = logging.getLogger(__name__)


def enviar_verificacion(request, user):
    """Envía el enlace de verificación. Lanza excepción si el correo falla."""
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    url = request.build_absolute_uri(reverse('activate', args=[uid, token]))
    send_mail(
        'Verifica tu cuenta en WebPlayground',
        f'Hola {user.username}, confirma tu cuenta ingresando a este enlace:\n\n{url}\n\n'
        'Si no creaste esta cuenta, ignora este mensaje.',
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
    )


def notificar_cambio_password(user):
    """Avisa por correo que la contraseña cambió. Nunca rompe el flujo si falla."""
    if not user.email:
        return
    try:
        send_mail(
            'Tu contraseña fue cambiada',
            f'Hola {user.username}, tu contraseña se cambió correctamente.\n'
            'Si no fuiste tú, restablécela de inmediato o contacta al administrador.',
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
        )
    except Exception:
        logger.exception('No se pudo enviar el aviso de cambio de contraseña')
