from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from .forms import CandidateFilterForm, CandidateForm
from .models import Candidate


# Create your views here.
def candidates_list(request):
    filters = request.GET.copy()
    if filters.get('category') == 'all':
        filters['category'] = ''
    form = CandidateFilterForm(filters or None)
    candidates = Candidate.objects.order_by('title', 'id').prefetch_related('category')

    if form.is_valid():
        search_query = form.cleaned_data['q']
        category = form.cleaned_data['category']
        year = form.cleaned_data['year']
        if search_query:
            candidates = candidates.filter(title__icontains=search_query)
        if category:
            candidates = candidates.filter(category=category)
        if year is not None:
            candidates = candidates.filter(year=year)

    # Пагинация
    paginator = Paginator(candidates, 5)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "candidates/candidates_list.html",
        {
            "page_obj": page_obj,  # объект страницы
            "paginator": paginator,
            "is_paginated": page_obj.has_other_pages(),
            "form": form,
        },
    )


def candidate_detail(request, candidate_id):

    candidate = get_object_or_404(
        Candidate.objects.prefetch_related('category'),
        pk=candidate_id
    )

    return render(
        request,
        "candidates/candidate_detail.html",
        {
            "candidate": candidate,
        },
        status=200,
    )


def candidate_form(request, candidate_id=None):
    candidate = None
    if candidate_id is not None:
        candidate = get_object_or_404(Candidate, pk=candidate_id)

    if request.method == 'POST':
        form = CandidateForm(request.POST, request.FILES, instance=candidate)
        if form.is_valid():
            candidate = form.save()
            return redirect('candidates:candidate_detail', candidate_id=candidate.pk)
    else:
        form = CandidateForm(instance=candidate)

    return render(request, 'object_form.html', {
        'form': form,
        'title': 'Редактировать кандидата' if candidate else 'Добавить кандидата',
        'cancel_url': (
            reverse('candidates:candidate_detail', args=[candidate.pk])
            if candidate else reverse('candidates:candidates_list')
        ),
    })


def candidate_delete(request, candidate_id):
    candidate = get_object_or_404(Candidate, pk=candidate_id)
    if request.method == 'POST':
        candidate.delete()
        return redirect('candidates:candidates_list')

    return render(request, 'confirm_delete.html', {
        'title': 'Удалить кандидата',
        'object_name': candidate.title,
        'consequences': 'Фильм будет убран из вариантов голосований. Голоса за него будут удалены.',
        'cancel_url': reverse('candidates:candidate_detail', args=[candidate.pk]),
    })
