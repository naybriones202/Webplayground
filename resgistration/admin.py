from django.contrib import admin
from .models import Profile


class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'link', 'telefono', 'otp_enabled')
    # El secreto de Authenticator no se muestra ni se edita desde el admin
    exclude = ('otp_secret',)


admin.site.register(Profile, ProfileAdmin)
