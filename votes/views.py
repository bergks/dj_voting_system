from django.db.models import Count, F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from voting_system.utils import DataMixin
from .forms import STATUS_MAP, PollFilterForm, PollForm
from .models import Vote, Poll


class PollListView(DataMixin, ListView):
    model = Poll
    template_name = 'votes/poll_list.html'
    context_object_name = 'polls'
    ordering = ('-created_at', 'id')
    title_page = 'Список голосований'

    def get_queryset(self):
        self.form = PollFilterForm(self.request.GET or None)
        polls = super().get_queryset()

        if self.form.is_valid():
            search_query = self.form.cleaned_data['q']
            status_code = STATUS_MAP.get(self.form.cleaned_data['status'])
            sort = self.form.cleaned_data['sort']
            if search_query:
                polls = polls.filter(question__icontains=search_query)
            if status_code:
                polls = polls.filter(status=status_code)
            if sort:
                polls = polls.order_by(sort, 'id')

        return polls

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = self.form
        return context


class PollDetailView(DataMixin, DetailView):
    model = Poll
    template_name = 'votes/poll_detail.html'
    context_object_name = 'poll'
    pk_url_kwarg = 'poll_id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        poll = self.object
        choices_data = poll.choices.annotate(
            votes_count=Count('votes', filter=Q(votes__poll_id=poll.pk))
        ).values(
            'title',
            'votes_count'
        )
        return self.get_mixin_context(context, title=poll.question, choices_data=choices_data)


class PollCreateView(DataMixin, CreateView):
    model = Poll
    form_class = PollForm
    template_name = 'object_form.html'
    title_page = 'Создать голосование'
    extra_context = {'cancel_url': reverse_lazy('votes:poll_list')}

    def get_success_url(self):
        return reverse('votes:poll_detail', args=[self.object.pk])


class PollUpdateView(DataMixin, UpdateView):
    model = Poll
    form_class = PollForm
    template_name = 'object_form.html'
    pk_url_kwarg = 'poll_id'
    title_page = 'Редактировать голосование'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url'] = self.get_success_url()
        return context

    def get_success_url(self):
        return reverse('votes:poll_detail', args=[self.object.pk])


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
