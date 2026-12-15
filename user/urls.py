from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
from django.views.generic import TemplateView
from . import views
from .forms import ChangePasswordForm, LoginForm, NewPasswordForm, ResetPasswordForm

app_name = 'user'

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('register/done/', TemplateView.as_view(
        template_name='user/status.html',
        extra_context={
            'title': 'Регистрация завершена',
            'description': 'Учётная запись создана. Теперь вы можете войти.',
            'link_name': 'user:login',
            'link_label': 'Войти',
        },
    ), name='register_done'),
    path('login/', auth_views.LoginView.as_view(
        template_name='user/form.html',
        authentication_form=LoginForm,
        extra_context={
            'submit_label': 'Войти',
            'link_name': 'user:password_reset',
            'link_label': 'Забыли пароль?',
        },
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('profile/edit/', views.ProfileUpdateView.as_view(), name='profile_edit'),
    path('password/change/', auth_views.PasswordChangeView.as_view(
        template_name='user/form.html',
        form_class=ChangePasswordForm,
        success_url=reverse_lazy('user:password_change_done'),
        extra_context={'submit_label': 'Сменить пароль'},
    ), name='password_change'),
    path('password/change/done/', auth_views.PasswordChangeDoneView.as_view(
        template_name='user/status.html',
        extra_context={
            'description': 'Пароль успешно изменён.',
            'link_name': 'user:profile',
            'link_label': 'Вернуться в профиль',
        },
    ), name='password_change_done'),
    path('password/reset/', auth_views.PasswordResetView.as_view(
        template_name='user/form.html',
        form_class=ResetPasswordForm,
        email_template_name='user/password_reset_email.txt',
        subject_template_name='user/password_reset_subject.txt',
        success_url=reverse_lazy('user:password_reset_done'),
        extra_context={
            'description': 'Введите электронную почту, указанную в профиле.',
            'submit_label': 'Отправить ссылку',
        },
    ), name='password_reset'),
    path('password/reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='user/status.html',
        extra_context={
            'description': 'Если с этим адресом связана активная учётная запись, письмо со ссылкой отправлено.',
            'link_name': 'user:login',
            'link_label': 'Ко входу',
        },
    ), name='password_reset_done'),
    path('password/reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='user/form.html',
        form_class=NewPasswordForm,
        success_url=reverse_lazy('user:password_reset_complete'),
        extra_context={'submit_label': 'Сохранить новый пароль'},
    ), name='password_reset_confirm'),
    path('password/reset/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='user/status.html',
        extra_context={
            'description': 'Новый пароль сохранён. Теперь вы можете войти.',
            'link_name': 'user:login',
            'link_label': 'Войти',
        },
    ), name='password_reset_complete'),
]
