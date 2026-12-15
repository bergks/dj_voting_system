from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_POST, require_http_methods
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from voting_system.utils import DataMixin
from .forms import STATUS_MAP, PollDescriptionForm, PollFilterForm, PollForm, VoteForm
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
    queryset = Poll.objects.select_related('author')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        poll = self.object
        choices_data = poll.choices.annotate(
            votes_count=Count('votes', filter=Q(votes__poll_id=poll.pk))
        ).values(
            'id',
            'title',
            'votes_count'
        ).order_by('title', 'id')
        user = self.request.user
        has_voted = user.is_authenticated and poll.votes.filter(user=user).exists()
        context['has_voted'] = has_voted
        context['is_author'] = user.is_authenticated and poll.author_id == user.pk
        context['removed_choices_votes'] = poll.votes.filter(choice__isnull=True).count()
        if user.is_authenticated and not has_voted and poll.status == Poll.PollStatus.ACTIVE:
            context['vote_form'] = VoteForm(poll)
        return self.get_mixin_context(context, title=poll.question, choices_data=choices_data)


@method_decorator(transaction.atomic, name='post')
class PollCreateView(LoginRequiredMixin, DataMixin, CreateView):
    model = Poll
    form_class = PollForm
    template_name = 'object_form.html'
    title_page = 'Создать голосование'
    extra_context = {'cancel_url': reverse_lazy('votes:poll_list')}

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Голосование создано.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('votes:poll_detail', args=[self.object.pk])


class PollUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    model = Poll
    form_class = PollDescriptionForm
    template_name = 'object_form.html'
    pk_url_kwarg = 'poll_id'
    title_page = 'Редактировать голосование'

    def get_queryset(self):
        return super().get_queryset().filter(author=self.request.user)

    def form_valid(self, form):
        updated = self.get_queryset().filter(pk=self.object.pk).update(
            description=form.cleaned_data['description'],
        )
        if not updated:
            raise Http404
        messages.success(self.request, 'Описание сохранено.')
        return redirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url'] = self.get_success_url()
        return context

    def get_success_url(self):
        return reverse('votes:poll_detail', args=[self.object.pk])


@login_required
@require_POST
def poll_vote(request, poll_id):
    with transaction.atomic():
        poll = get_object_or_404(Poll, pk=poll_id)
        form = VoteForm(poll, request.POST)
        if poll.status != Poll.PollStatus.ACTIVE:
            messages.error(request, 'Голосование завершено.')
        elif form.is_valid():
            _, created = Vote.objects.get_or_create(
                poll=poll,
                user=request.user,
                defaults={'choice': form.cleaned_data['choice']},
            )
            if created:
                messages.success(request, 'Ваш голос принят.')
            else:
                messages.error(request, 'Вы уже проголосовали.')
        else:
            for error in form.errors['choice']:
                messages.error(request, error)
    return redirect('votes:poll_detail', poll_id=poll_id)


@login_required
@require_POST
def poll_finish(request, poll_id):
    poll = get_object_or_404(Poll, pk=poll_id, author=request.user)
    updated = Poll.objects.filter(
        pk=poll.pk,
        author=request.user,
        status=Poll.PollStatus.ACTIVE,
    ).update(status=Poll.PollStatus.FINISHED)
    if updated:
        messages.success(request, 'Голосование завершено.')
    return redirect('votes:poll_detail', poll_id=poll_id)


@login_required
@require_http_methods(['GET', 'HEAD', 'POST'])
def poll_delete(request, poll_id):
    poll = get_object_or_404(Poll, pk=poll_id)
    if not poll.can_delete(request.user):
        raise PermissionDenied
    if request.method == 'POST':
        poll.delete()
        messages.success(request, 'Голосование удалено.')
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

    return render(request, "votes/statistics.html", {
        "total_polls": total_polls,
        "total_votes": total_votes,
        'active': status_polls['active'],
        'finish': status_polls['finished'],
        "stats": stats,
        }
    )


def page_not_found(request, exception):
    return render(request, "pages/404.html", status=404)
