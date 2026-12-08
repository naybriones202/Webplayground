from django.urls import reverse, reverse_lazy
from django.views.generic.detail import DetailView
from django.views.generic.edit import CreateView, DeleteView, UpdateView
from django.views.generic.list import ListView

from .forms import PageForm
from .mixins import StaffRequiredMixin
from .models import Page


class PageListView(ListView):
    model = Page
    template_name = 'pages/page_list.html'
    context_object_name = 'pages'


class PageDetailView(DetailView):
    model = Page
    template_name = 'pages/page_detail.html'
    context_object_name = 'page'


class PageCreate(StaffRequiredMixin, CreateView):
    model = Page
    form_class = PageForm
    template_name = 'pages/page_create.html'
    success_url = reverse_lazy('pages')


class PageUpdate(StaffRequiredMixin, UpdateView):
    model = Page
    form_class = PageForm
    template_name = 'pages/page_update.html'

    def get_success_url(self):
        return reverse('page_update', args=[self.object.id]) + '?ok'


class PageDelete(StaffRequiredMixin, DeleteView):
    model = Page
    template_name = 'pages/page_delete.html'
    success_url = reverse_lazy('pages')
