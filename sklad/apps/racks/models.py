from django.db import models

from ..core.models import ActivatedModel, TimeStampedModel


class Zone(TimeStampedModel, ActivatedModel):
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Код',
    )

    description = models.TextField(
        blank=True,
        verbose_name='Описание',
    )

    class Meta:
        verbose_name = 'зона'
        verbose_name_plural = 'Зоны'

    def __str__(self):
        return self.code


class Rack(TimeStampedModel, ActivatedModel):
    code = models.CharField(
        max_length=50,
        verbose_name='Код',
    )

    length = models.FloatField(verbose_name='Длина (м)')
    width = models.FloatField(verbose_name='Ширина (м)')
    height = models.FloatField(verbose_name='Высота (м)')
    weight = models.FloatField(verbose_name='Вес (кг)')

    rows = models.PositiveIntegerField(verbose_name='Число ярусов')
    cells_per_row = models.PositiveIntegerField(verbose_name='Число ячеек в ярусе')

    cell_length = models.FloatField(verbose_name='Длина ячейки (см)')
    cell_width = models.FloatField(verbose_name='Ширина ячейки (см)')
    cell_height = models.FloatField(verbose_name='Высота ячейки (см)')
    cell_max_weight = models.FloatField(verbose_name='Макс. нагрузка на ячейку (кг)')

    zone = models.ForeignKey(
        Zone,
        on_delete=models.PROTECT,
        related_name='racks',
        verbose_name='Зона',
    )

    @property
    def address(self):
        return f'{self.zone.code}-{self.code}'

    @property
    def cell_count(self):
        return self.rows * self.cells_per_row

    @property
    def cell_volume(self):
        return self.cell_length * self.cell_width * self.cell_height

    @property
    def total_cells_volume(self):
        return self.cell_count * self.cell_volume

    @property
    def total_cells_max_weight(self):
        return self.cell_count * self.cell_max_weight

    class Meta:
        verbose_name = 'стеллаж'
        verbose_name_plural = 'Стеллажи'

    def __str__(self):
        return self.address
