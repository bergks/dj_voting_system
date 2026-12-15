from django.urls import path
from . import views

app_name = "votes"

urlpatterns = [
    path('', views.PollListView.as_view(), name='poll_list'),
    path('statistics/', views.statistics, name='statistics'),
    path('create/', views.PollCreateView.as_view(), name='poll_create'),
    path('<int:poll_id>/', views.PollDetailView.as_view(), name='poll_detail'),
    path('<int:poll_id>/edit/', views.PollUpdateView.as_view(), name='poll_edit'),
    path('<int:poll_id>/vote/', views.poll_vote, name='poll_vote'),
    path('<int:poll_id>/finish/', views.poll_finish, name='poll_finish'),
    path('<int:poll_id>/delete/', views.poll_delete, name='poll_delete'),
]
