from django.db import models

from ..core.models import TimeStampedModel


class Category(TimeStampedModel):
    name = models.CharField(
        max_length=256,
        unique=True,
        verbose_name='Название',
    )

    slug = models.SlugField(
        unique=True,
        verbose_name='Идентификатор',
        help_text=(
            'Идентификатор страницы для URL; разрешены символы '
            'латиницы, цифры, дефис и подчёркивание.'
        ),
    )

    description = models.TextField(
        blank=True,
        verbose_name='Описание',
    )

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Product(TimeStampedModel):
    name = models.CharField(
        max_length=256,
        unique=True,
        verbose_name='Название',
    )

    sku = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Артикул',
    )

    description = models.TextField(
        blank=True,
        verbose_name='Описание',
    )

    image = models.ImageField(
        upload_to='product_images',
        blank=True,
        verbose_name='Изображение',
    )

    length = models.FloatField(verbose_name='Длина (см)')
    width = models.FloatField(verbose_name='Ширина (см)')
    height = models.FloatField(verbose_name='Высота (см)')
    weight = models.FloatField(verbose_name='Вес (кг)')

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='products',
        verbose_name='Категория',
    )

    @property
    def volume(self):
        return self.length * self.width * self.height

    class Meta:
        verbose_name = 'товар'
        verbose_name_plural = 'Товары'

    def __str__(self):
        return f'{self.name} ({self.sku})'
