from django.urls import path
from . import views

app_name = "votes"

urlpatterns = [
    path('', views.poll_list, name='poll_list'),
    path('statistics/', views.statistics, name='statistics'),
    path('create/', views.poll_form, name='poll_create'),
    path('<int:poll_id>/', views.poll_detail, name='poll_detail'),
    path('<int:poll_id>/edit/', views.poll_form, name='poll_edit'),
    path('<int:poll_id>/finish/', views.poll_finish, name='poll_finish'),
    path('<int:poll_id>/delete/', views.poll_delete, name='poll_delete'),
]
