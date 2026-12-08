from django.contrib.auth.mixins import UserPassesTestMixin


class StaffRequiredMixin(UserPassesTestMixin):
    """
    Mixin de identificación: solo deja pasar a usuarios autenticados que
    sean staff. Si el usuario no ha iniciado sesión lo redirige al login
    (settings.LOGIN_URL); si ya inició sesión pero no es staff, recibe un 403.
    """

    def test_func(self):
        return self.request.user.is_staff
