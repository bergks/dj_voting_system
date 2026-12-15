from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.generic import CreateView, TemplateView, UpdateView
from voting_system.utils import DataMixin
from votes.models import Poll
from .forms import ProfileForm, RegisterForm


@method_decorator(transaction.atomic, name='post')
class RegisterView(DataMixin, CreateView):
    form_class = RegisterForm
    template_name = 'user/form.html'
    title_page = 'Регистрация'
    success_url = reverse_lazy('user:register_done')
    extra_context = {'submit_label': 'Зарегистрироваться'}


class ProfileView(LoginRequiredMixin, DataMixin, TemplateView):
    template_name = 'user/profile.html'
    title_page = 'Личный профиль'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        polls = Poll.objects.order_by('-created_at', 'id')
        context['my_polls'] = polls.filter(author=self.request.user)
        context['participated_polls'] = polls.filter(votes__user=self.request.user)
        return context


class ProfileUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    form_class = ProfileForm
    template_name = 'object_form.html'
    title_page = 'Редактировать профиль'
    success_url = reverse_lazy('user:profile')
    extra_context = {'cancel_url': success_url}

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        self.object = form.save(commit=False)
        self.object.save(update_fields=['first_name', 'email'])
        messages.success(self.request, 'Профиль обновлён.')
        return redirect(self.get_success_url())
