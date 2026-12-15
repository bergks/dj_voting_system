from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST, require_http_methods
from .forms import STATUS_MAP, PollFilterForm, PollForm
from .models import Vote, Poll


def poll_list(request):
    form = PollFilterForm(request.GET or None)
    polls = Poll.objects.all()
    sort = '-created_at'

    if form.is_valid():
        search_query = form.cleaned_data['q']
        status_code = STATUS_MAP.get(form.cleaned_data['status'])
        sort = form.cleaned_data['sort'] or sort
        if search_query:
            polls = polls.filter(question__icontains=search_query)
        if status_code:
            polls = polls.filter(status=status_code)

    paginator = Paginator(polls.order_by(sort, 'id'), 5)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "votes/poll_list.html",
        {
            "page_obj": page_obj,
            "paginator": paginator,
            "is_paginated": page_obj.has_other_pages(),
            "form": form,
        },
    )


def poll_detail(request, poll_id):
    poll = get_object_or_404(
        Poll,
        pk=poll_id
    )

    choices_data = poll.choices.annotate(
        votes_count=Count('votes', filter=Q(votes__poll_id=poll.pk))
        ).values(
        'title',
        'votes_count'
        )

    return render(
        request,
        "votes/poll_detail.html",
        {
            "poll": poll,
            "choices_data": choices_data,
        },
        status=200,
    )


def poll_form(request, poll_id=None):
    poll = None
    if poll_id is not None:
        poll = get_object_or_404(Poll, pk=poll_id)

    if request.method == 'POST':
        form = PollForm(request.POST, instance=poll)
        if form.is_valid():
            poll = form.save()
            return redirect('votes:poll_detail', poll_id=poll.pk)
    else:
        form = PollForm(instance=poll)

    return render(request, 'object_form.html', {
        'form': form,
        'title': 'Редактировать голосование' if poll else 'Создать голосование',
        'cancel_url': (
            reverse('votes:poll_detail', args=[poll.pk])
            if poll else reverse('votes:poll_list')
        ),
    })



def poll_finish(request, poll_id):
    updated = Poll.objects.filter(
        pk=poll_id,
        status=Poll.PollStatus.ACTIVE,
    ).update(status=Poll.PollStatus.FINISHED)
    if not updated:
        raise Http404
    return redirect('votes:poll_detail', poll_id=poll_id)


def poll_delete(request, poll_id):
    poll = get_object_or_404(Poll, pk=poll_id)
    if request.method == 'POST':
        poll.delete()
        return redirect('votes:poll_list')

    return render(request, 'confirm_delete.html', {
        'title': 'Удалить голосование',
        'object_name': poll.question,
        'consequences': 'Все голоса в этом голосовании будут удалены.',
        'cancel_url': reverse('votes:poll_detail', args=[poll.pk]),
    })


def statistics(request):

    total_polls = Poll.objects.count()
    total_votes = Vote.objects.count()
    status_polls = Poll.objects.aggregate(
        active=Count('id', filter=Q(status=Poll.PollStatus.ACTIVE)),
        finished=Count('id', filter=Q(status=Poll.PollStatus.FINISHED)),
    )

    stats = (
        Poll.objects.annotate(votes_count=Count("votes"))
        .values("question", "votes_count")
        .order_by("votes_count")
    )

    recent_votes = (
        Vote.objects
        .annotate(
            username=F("user__username"),
            question=F("poll__question"),
            title=F("choice__title"),
        )
        .values("username", "question", "title", "created_at")
        .order_by("-created_at")[:5]
    )

    return render(request, "votes/statistics.html", {
        "total_polls": total_polls,
        "total_votes": total_votes,
        'active': status_polls['active'],
        'finish': status_polls['finished'],
        "stats": stats,
        "recent_votes": recent_votes,
        }
    )


def page_not_found(request, exception):
    return render(request, "pages/404.html", status=404)
