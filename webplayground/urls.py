from django.conf import settings
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('', include('core.urls')),
    path('pages/', include('pages.urls')),
    # Login, logout, registro, verificación, perfil, Authenticator y contraseñas
    # viven en resgistration/urls.py (no repetirlos aquí ni incluir django.contrib.auth.urls).
    path('accounts/', include('resgistration.urls')),
    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    from django.conf.urls.static import static
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
