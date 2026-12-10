from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to='profiles', null=True, blank=True)
    bio = models.TextField(null=True, blank=True)
    link = models.URLField(max_length=200, null=True, blank=True)
    direccion = models.CharField('Dirección', max_length=200, blank=True)
    telefono = models.CharField(
        'Teléfono', max_length=15, blank=True,
        validators=[RegexValidator(r'^\+?\d{7,15}$', 'Ingresa un teléfono válido.')],
    )
    # Google Authenticator (TOTP)
    otp_secret = models.CharField(max_length=32, blank=True)
    otp_enabled = models.BooleanField(default=False)

    class Meta:
        ordering = ['user__username']

    def __str__(self):
        return self.user.username
