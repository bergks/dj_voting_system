from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_http_methods
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from voting_system.utils import DataMixin
from .forms import CandidateFilterForm, CandidateForm
from .models import Candidate


class CandidateListView(DataMixin, ListView):
    model = Candidate
    template_name = 'candidates/candidates_list.html'
    context_object_name = 'candidates'
    ordering = ('title', 'id')
    title_page = 'Список кандидатов для голосований'

    def get_queryset(self):
        filters = self.request.GET.copy()
        if filters.get('category') == 'all':
            filters['category'] = ''
        self.form = CandidateFilterForm(filters or None)
        candidates = super().get_queryset().prefetch_related('category')

        if self.form.is_valid():
            search_query = self.form.cleaned_data['q']
            category = self.form.cleaned_data['category']
            year = self.form.cleaned_data['year']
            if search_query:
                candidates = candidates.filter(title__icontains=search_query)
            if category:
                candidates = candidates.filter(category=category)
            if year is not None:
                candidates = candidates.filter(year=year)

        return candidates

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = self.form
        return context


class CandidateDetailView(DataMixin, DetailView):
    model = Candidate
    template_name = 'candidates/candidate_detail.html'
    context_object_name = 'candidate'
    pk_url_kwarg = 'candidate_id'
    queryset = Candidate.objects.prefetch_related('category')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, title=self.object.title)


class CandidateAdminMixin(LoginRequiredMixin, PermissionRequiredMixin):
    def has_permission(self):
        return self.request.user.is_staff and super().has_permission()


class CandidateCreateView(CandidateAdminMixin, DataMixin, CreateView):
    model = Candidate
    form_class = CandidateForm
    template_name = 'object_form.html'
    title_page = 'Добавить кандидата'
    extra_context = {'cancel_url': reverse_lazy('candidates:candidates_list')}
    permission_required = 'candidates.add_candidate'

    def get_success_url(self):
        return reverse('candidates:candidate_detail', args=[self.object.pk])


class CandidateUpdateView(CandidateAdminMixin, DataMixin, UpdateView):
    model = Candidate
    form_class = CandidateForm
    template_name = 'object_form.html'
    pk_url_kwarg = 'candidate_id'
    title_page = 'Редактировать кандидата'
    permission_required = 'candidates.change_candidate'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url'] = self.get_success_url()
        return context

    def get_success_url(self):
        return reverse('candidates:candidate_detail', args=[self.object.pk])


@login_required
@require_http_methods(['GET', 'HEAD', 'POST'])
def candidate_delete(request, candidate_id):
    if not (request.user.is_staff and request.user.has_perm('candidates.delete_candidate')):
        raise PermissionDenied
    candidate = get_object_or_404(Candidate, pk=candidate_id)
    if request.method == 'POST':
        candidate.delete()
        return redirect('candidates:candidates_list')

    return render(request, 'confirm_delete.html', {
        'title': 'Удалить кандидата',
        'object_name': candidate.title,
        'consequences': 'Фильм будет убран из вариантов голосований. Поданные голоса останутся в итогах.',
        'cancel_url': reverse('candidates:candidate_detail', args=[candidate.pk]),
    })
