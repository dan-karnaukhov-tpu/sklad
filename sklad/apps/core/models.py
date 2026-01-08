from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Создано',
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Обновлено',
    )

    class Meta:
        abstract = True


class ActivatedModel(models.Model):
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активно',
    )

    class Meta:
        abstract = True
