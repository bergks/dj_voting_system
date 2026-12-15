from django import forms
from candidates.models import Candidate
from .models import Poll


STATUS_MAP = {
    'active': Poll.PollStatus.ACTIVE,
    'finished': Poll.PollStatus.FINISHED,
}


class PollFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        label='Вопрос',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Поиск по вопросу...',
        })
    )
    status = forms.ChoiceField(
        choices=(
            ('all', 'Все статусы'),
            ('active', 'Активные'),
            ('finished', 'Завершённые'),
        ),
        required=False,
        label='Статус',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    sort = forms.ChoiceField(
        choices=(
            ('-created_at', 'Сначала новые'),
            ('created_at', 'Сначала старые'),
            ('question', 'Вопрос от А до Я'),
            ('-question', 'Вопрос от Я до А'),
            ('status', 'Сначала активные'),
            ('-status', 'Сначала завершённые'),
            ('description', 'По описанию по возрастанию'),
            ('-description', 'По описанию по убыванию'),
            ('id', 'По номеру по возрастанию'),
            ('-id', 'По номеру по убыванию'),
            ('pk', 'По идентификатору по возрастанию'),
            ('-pk', 'По идентификатору по убыванию'),
        ),
        required=False,
        label='Сортировка',
        widget=forms.Select(attrs={'class': 'form-select'})
    )


class PollForm(forms.ModelForm):
    class Meta:
        model = Poll
        fields = ('question', 'description', 'choices')
        labels = {
            'choices': 'Фильмы для голосования',
        }
        widgets = {
            'question': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'choices': forms.CheckboxSelectMultiple(attrs={
                'class': 'form-check-input rounded-circle',
                'data-min-choices': '2',
            }),
        }
        help_texts = {
            'choices': 'Отметьте минимум два фильма.',
        }

    def clean_choices(self):
        choices = self.cleaned_data['choices']
        if len(choices) < 2:
            raise forms.ValidationError('Выберите минимум два фильма.')
        return choices

    def clean(self):
        cleaned_data = super().clean()
        question = cleaned_data.get('question')
        if question and self.instance.status == Poll.PollStatus.ACTIVE:
            polls = Poll.objects.filter(
                question=question,
                status=Poll.PollStatus.ACTIVE,
            ).exclude(pk=self.instance.pk)
            if polls.exists():
                raise forms.ValidationError('Голосование с таким вопросом уже активно.')
        return cleaned_data


class PollDescriptionForm(forms.ModelForm):
    class Meta:
        model = Poll
        fields = ('description',)
        widgets = {
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class VoteForm(forms.Form):
    choice = forms.ModelChoiceField(
        queryset=Candidate.objects.none(),
        label='Ваш выбор',
        widget=forms.Select(attrs={'class': 'form-select'}),
        error_messages={'invalid_choice': 'Выберите фильм из этого голосования.'},
    )

    def __init__(self, poll, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['choice'].queryset = poll.choices.order_by('title', 'id')
