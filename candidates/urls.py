from django.urls import path
from . import views

app_name = 'candidates'

urlpatterns = [
    path('', views.candidates_list, name='candidates_list'),
    path('create/', views.candidate_form, name='candidate_create'),
    path('<int:candidate_id>', views.candidate_detail, name='candidate_detail'),
    path('<int:candidate_id>/edit/', views.candidate_form, name='candidate_edit'),
    path('<int:candidate_id>/delete/', views.candidate_delete, name='candidate_delete'),
]
