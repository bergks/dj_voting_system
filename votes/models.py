from django.conf import settings
from django.db import models
from user.models import BaseModel


class Poll(BaseModel):
    class PollStatus(models.TextChoices):
        ACTIVE = "AC", "Активно"
        FINISHED = "FN", "Завершено"

    question = models.CharField(
        max_length=256,
        verbose_name='Вопрос')
    description = models.TextField(
        blank=True,
        null=True,
        verbose_name='Описание')
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='polls',
        null=True,
        verbose_name='Автор'
    )
    status = models.CharField(
        max_length=2,
        choices=PollStatus,
        default=PollStatus.ACTIVE,
        verbose_name='Статус'
    )
    choices = models.ManyToManyField(
        'candidates.Candidate',
        related_name='polls',
        verbose_name='Варианты ответа'
    )

    class Meta:
        verbose_name = 'Голосование'
        verbose_name_plural = 'Голосования'
        permissions = [
            ('moderate_poll', 'Может удалять чужие голосования'),
        ]

    def __str__(self):
        return self.question

    def can_delete(self, user):
        return user.is_authenticated and (
            self.author_id == user.pk or user.has_perm('votes.moderate_poll')
        )


class Vote(BaseModel):
    poll = models.ForeignKey(
        Poll,
        on_delete=models.CASCADE,
        related_name='votes',
        verbose_name='Голосование'
    )
    choice = models.ForeignKey(
        'candidates.Candidate',
        on_delete=models.SET_NULL,
        null=True,
        related_name='votes',
        verbose_name='Выбор'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='votes',
        verbose_name='Пользователь'
    )

    class Meta:
        verbose_name = 'Голос'
        verbose_name_plural = 'Голоса'
        constraints = [
            models.UniqueConstraint(fields=('poll', 'user'), name='unique_vote_per_poll'),
        ]
