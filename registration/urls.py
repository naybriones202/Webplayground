from django.urls import path
from .views import SignUpView, VerifyEmailView, CustomPasswordChangeView

urlpatterns = [
    path('signup/', SignUpView.as_view(), name="signup"),
    path('verify-email/', VerifyEmailView.as_view(), name="verify_email"),
    path('password_change/', CustomPasswordChangeView.as_view(), name="password_change"),
]