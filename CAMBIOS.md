# Cambios (verificación por Gmail, aviso de contraseña, dirección/teléfono y Google Authenticator)

Descomprime este zip sobre la carpeta de tu proyecto (junto a `manage.py`) y acepta sobrescribir.

## Archivos modificados o nuevos
- `webplayground/settings.py`: el correo ya no se queda en consola (la última línea anulaba el SMTP de Gmail).
  Con `EMAIL_HOST_USER` y `EMAIL_HOST_PASSWORD` definidos se envía por Gmail; sin ellas, por consola.
- `webplayground/urls.py`: quité las rutas de login/contraseñas duplicadas y el `include('django.contrib.auth.urls')`,
  que tenían prioridad sobre `resgistration/urls.py` e impedían que funcionaran las vistas nuevas.
- `resgistration/models.py`, `forms.py`, `views.py`, `urls.py`, `admin.py`, `tests.py`, `utils.py` (nuevo)
- `resgistration/migrations/0002_profile_direccion_telefono_otp.py` (nuevo)
- Plantillas nuevas: `verify_sent.html`, `verify_fail.html`, `otp_verify.html`, `otp_setup.html`
- Plantillas modificadas: `login.html`, `profile.html`

## Pasos
```
pip install Pillow pyotp "qrcode[pil]"
python manage.py migrate
python manage.py test pages resgistration
```
Contraseña de aplicación de Google: myaccount.google.com/apppasswords (requiere verificación en 2 pasos).
En PythonAnywhere define las dos variables en el archivo WSGI antes de cargar la aplicación:
`os.environ['EMAIL_HOST_USER'] = '...'` y `os.environ['EMAIL_HOST_PASSWORD'] = '...'`, y haz Reload.
