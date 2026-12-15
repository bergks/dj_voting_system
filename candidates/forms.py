from django import forms
from .models import Candidate, Category


class CandidateFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        label='Название',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Поиск по названию...',
        })
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.order_by('title'),
        to_field_name='slug',
        required=False,
        label='Категория',
        empty_label='Все категории',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    year = forms.IntegerField(
        required=False,
        label='Год премьеры',
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )


class CandidateForm(forms.ModelForm):
    class Meta:
        model = Candidate
        fields = ('title', 'director', 'year', 'category', 'description', 'poster')
        labels = {
            'director': 'Режиссёр',
            'category': 'Жанры',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'director': forms.TextInput(attrs={'class': 'form-control'}),
            'year': forms.NumberInput(attrs={'class': 'form-control'}),
            'category': forms.CheckboxSelectMultiple(attrs={
                'class': 'form-check-input rounded-circle',
            }),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'poster': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
        help_texts = {
            'category': 'Можно отметить несколько жанров.',
            'poster': 'Постер можно загрузить при создании или редактировании фильма.',
        }
