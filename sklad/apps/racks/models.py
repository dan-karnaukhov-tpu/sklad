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

    @property
    def occupied_cells(self):
        return list(self.product_placements.values_list('cell', flat=True))

    @property
    def occupied_cells_count(self):
        return self.product_placements.count()

    @property
    def occupied_volume(self):
        total = 0

        for placement in self.product_placements.all():
            total += placement.product.volume * placement.quantity

        return total

    @property
    def occupied_weight(self):
        total = 0

        for placement in self.product_placements.all():
            total += placement.product.weight * placement.quantity

        return total

    @property
    def volume_fill_percentage(self):
        if self.total_cells_volume == 0:
            return 0

        return (self.occupied_volume / self.total_cells_volume) * 100

    @property
    def free_cells(self):
        occupied = set(self.occupied_cells)
        free_cells_list = []

        for cell_num in range(1, self.cell_count + 1):
            cell_address = f'{self.address}-{cell_num:02d}'

            if cell_address not in occupied:
                free_cells_list.append(cell_address)

        return free_cells_list

    @property
    def free_cells_count(self):
        return self.cell_count - self.occupied_cells_count

    @property
    def free_volume(self):
        return self.total_cells_volume - self.occupied_volume

    @property
    def free_weight(self):
        return self.total_cells_max_weight - self.occupied_weight

    class Meta:
        verbose_name = 'стеллаж'
        verbose_name_plural = 'Стеллажи'

    def is_cell_free(self, cell_address):
        return not self.product_placements.filter(cell=cell_address).exists()

    def __str__(self):
        return self.address
