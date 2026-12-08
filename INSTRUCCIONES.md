# Cómo integrar esto en webplayground

Descomprime cada zip en la carpeta del proyecto (junto a `manage.py`):
`webplayground_Pages.zip` → `pages/`, `webplayground_Core.zip` → `core/`,
`webplayground_Registration.zip` → `resgistration/`. Acepta sobrescribir.

## 1. webplayground/settings.py

```python
INSTALLED_APPS = [
    'core',
    'pages',
    'resgistration',
    'django.contrib.admin',
    # ... resto igual (ckeditor, etc.)
]

import os
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'home'
LOGOUT_REDIRECT_URL = 'home'

# En desarrollo, el email de "restaurar contraseña" sale por la consola:
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

## 2. webplayground/urls.py

```python
from django.conf import settings
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('', include('core.urls')),
    path('pages/', include('pages.urls')),
    path('accounts/', include('resgistration.urls')),
    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    from django.conf.urls.static import static
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

No incluyas `django.contrib.auth.urls`: `resgistration/urls.py` ya define login, logout,
register, profile y todo el flujo de password_reset con sus propios templates.

## 3. Dependencias, migraciones y pruebas

```
pip install Pillow
python manage.py makemigrations resgistration
python manage.py migrate
python manage.py test pages resgistration
```

## Rutas

`/pages/create/`, `/pages/update/<id>/`, `/pages/delete/<id>/`,
`/accounts/login/`, `/accounts/logout/`, `/accounts/register/`, `/accounts/profile/`,
`/accounts/password_reset/` (+ `done/`), `/accounts/reset/<uidb64>/<token>/`, `/accounts/reset/done/`
