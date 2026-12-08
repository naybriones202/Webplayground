from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.views.generic.edit import UpdateView

from .forms import ProfileForm, UserCreationFormWithEmail
from .models import Profile


class RegisterView(CreateView):
    form_class = UserCreationFormWithEmail
    template_name = 'resgistration/register.html'

    def get_success_url(self):
        return reverse_lazy('login') + '?register'


class ProfileUpdate(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    success_url = reverse_lazy('profile')
    template_name = 'resgistration/profile.html'

    def get_object(self, queryset=None):
        # Crea el perfil la primera vez que el usuario entra
        profile, _ = Profile.objects.get_or_create(user=self.request.user)
        return profile
