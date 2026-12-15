from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm, PasswordChangeForm, PasswordResetForm,
    SetPasswordForm, UserCreationForm,
)
from .models import User


class UserFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class RegisterForm(UserFormMixin, UserCreationForm):
    email = forms.EmailField(label='Электронная почта')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'email')
        labels = {'first_name': 'Отображаемое имя'}


class LoginForm(UserFormMixin, AuthenticationForm):
    pass


class ChangePasswordForm(UserFormMixin, PasswordChangeForm):
    pass


class ResetPasswordForm(UserFormMixin, PasswordResetForm):
    pass


class NewPasswordForm(UserFormMixin, SetPasswordForm):
    pass


class ProfileForm(UserFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'email')
        labels = {'first_name': 'Отображаемое имя'}
