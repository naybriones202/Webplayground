from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import views
from .forms import LoginForm, StyledSetPasswordForm

urlpatterns = [
    path('login/',
         views.LoginConOTP.as_view(
             template_name='resgistration/login.html',
             authentication_form=LoginForm),
         name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('activate/<uidb64>/<token>/', views.activate, name='activate'),
    path('profile/', views.ProfileUpdate.as_view(), name='profile'),

    # Google Authenticator
    path('otp/verify/', views.otp_verify, name='otp_verify'),
    path('otp/setup/', views.otp_setup, name='otp_setup'),

    # Restauración de contraseña
    path('password_reset/',
         auth_views.PasswordResetView.as_view(
             template_name='resgistration/password_reset.html',
             email_template_name='resgistration/password_reset_email.html',
             success_url=reverse_lazy('password_reset_done')),
         name='password_reset'),
    path('password_reset/done/',
         auth_views.PasswordResetDoneView.as_view(
             template_name='resgistration/password_reset_done.html'),
         name='password_reset_done'),
    path('reset/<uidb64>/<token>/',
         views.PasswordResetConfirmNotify.as_view(
             template_name='resgistration/password_reset_confirm.html',
             form_class=StyledSetPasswordForm,
             success_url=reverse_lazy('password_reset_complete')),
         name='password_reset_confirm'),
    path('reset/done/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='resgistration/password_reset_complete.html'),
         name='password_reset_complete'),

    # Cambio de contraseña (requiere sesión iniciada)
    path('password_change/',
         views.PasswordChangeNotify.as_view(
             template_name='resgistration/password_change_form.html',
             success_url=reverse_lazy('password_change_done')),
         name='password_change'),
    path('password_change/done/',
         auth_views.PasswordChangeDoneView.as_view(
             template_name='resgistration/password_change_done.html'),
         name='password_change_done'),
]
