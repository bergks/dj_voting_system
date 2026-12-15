from django.shortcuts import render
from votes.models import Poll
from django.db.models import Count
from django.views.generic import TemplateView
from voting_system.utils import DataMixin


class HomePageView(DataMixin, TemplateView):
    template_name = "pages/index.html"
    title_page = "Главная"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["top_poll"] = Poll.objects.annotate(votes_count=Count('votes')).order_by('-votes_count').first()
        return context


def page_not_found(request, exception):
    return render(request, 'pages/404.html', status=404)
