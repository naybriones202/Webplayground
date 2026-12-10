from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

urlpatterns = [
    path('', include('core.urls')),
    path('pages/', include('pages.urls')),

    path('accounts/login/', auth_views.LoginView.as_view(
        template_name='resgistration/login.html'),
        name='login'),
    path('accounts/password_change/', auth_views.PasswordChangeView.as_view(
        template_name='resgistration/password_change_form.html'),
         name='password_change'),
    path('accounts/password_change/done/', auth_views.PasswordChangeDoneView.as_view(
        template_name='resgistration/password_change_done.html'),
         name='password_change_done'),

    path('accounts/password_reset/', auth_views.PasswordResetView.as_view(
        template_name='resgistration/password_reset.html',
        email_template_name='resgistration/password_reset_email.html'),
        name='password_reset'),
    path('accounts/password_reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='resgistration/password_reset_done.html'),
        name='password_reset_done'),
    path('accounts/reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='resgistration/password_reset_confirm.html'),
        name='password_reset_confirm'),
    path('accounts/reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='resgistration/password_reset_complete.html'),
        name='password_reset_complete'),

    path('accounts/', include('django.contrib.auth.urls')),
    path('accounts/', include('resgistration.urls')),
    path('admin/', admin.site.urls),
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
