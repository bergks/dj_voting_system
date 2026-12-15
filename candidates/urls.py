from django.urls import path
from . import views

app_name = 'candidates'

urlpatterns = [
    path('', views.CandidateListView.as_view(), name='candidates_list'),
    path('create/', views.CandidateCreateView.as_view(), name='candidate_create'),
    path('<int:candidate_id>', views.CandidateDetailView.as_view(), name='candidate_detail'),
    path('<int:candidate_id>/edit/', views.CandidateUpdateView.as_view(), name='candidate_edit'),
    path('<int:candidate_id>/delete/', views.candidate_delete, name='candidate_delete'),
]
