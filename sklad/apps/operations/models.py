from django.contrib.auth import get_user_model
from django.db import models

from ..core.models import TimeStampedModel
from ..products.models import Product
from ..racks.models import Rack

User = get_user_model()


class ProductPlacement(TimeStampedModel):
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='placements',
        verbose_name='Товар',
    )

    rack = models.ForeignKey(
        Rack,
        on_delete=models.PROTECT,
        related_name='product_placements',
        verbose_name='Стеллаж',
    )

    cell = models.CharField(
        max_length=30,
        verbose_name='Ячейка',
    )

    batch_number = models.CharField(
        max_length=50,
        verbose_name='Номер партии',
    )

    quantity = models.PositiveIntegerField(verbose_name='Количество')

    class Meta:
        unique_together = ('product', 'rack', 'cell')
        verbose_name = 'расположение товара'
        verbose_name_plural = 'Расположения товара'
        ordering = ('cell',)

    def __str__(self):
        return f'{self.rack} - {self.product}'


class Operation(TimeStampedModel):
    OPERATION_TYPES = (
        ('arrival', 'Приёмка'),
        ('shipment', 'Выдача'),
    )

    type = models.CharField(
        max_length=30,
        choices=OPERATION_TYPES,
        verbose_name='Тип операции',
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='operations',
        verbose_name='Товар',
    )

    batch_number = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Номер партии',
    )

    quantity = models.PositiveIntegerField(verbose_name='Количество')

    operator = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='operations',
        verbose_name='Оператор',
    )

    notes = models.TextField(
        blank=True,
        verbose_name='Примечание',
    )

    class Meta:
        verbose_name = 'операция'
        verbose_name_plural = 'Операции'

    def __str__(self):
        return f'{self.type}'


class OperationDetail(models.Model):
    operation = models.ForeignKey(
        Operation,
        on_delete=models.CASCADE,
        related_name='details',
        verbose_name='Операция',
    )

    cell = models.CharField(
        max_length=30,
        verbose_name='Ячейка',
    )

    batch_number = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Номер партии (для выдачи)',
    )

    quantity = models.PositiveIntegerField(verbose_name='Количество')

    class Meta:
        verbose_name = 'деталь операции'
        verbose_name_plural = 'Детали операции'

    def __str__(self):
        return f'{self.cell} - {self.quantity} шт.'
