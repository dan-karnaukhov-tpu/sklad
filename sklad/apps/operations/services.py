from django.db.models import Sum

from ..products.models import Product
from ..racks.models import Rack
from .models import ProductPlacement


class ProductPlacementService:
    def __init__(self, product: Product, quantity: int, batch_number: str | None):
        self.product = product
        self.total_quantity = quantity
        self.batch_number = batch_number

    def can_place_product(self) -> bool:
        available_space = self._calculate_available_space()
        return self.total_quantity <= available_space['max_quantity']

    def place_product_in_cells(self) -> list[dict[str, int]] | None:
        if not self.batch_number:
            return None

        available_space = self._calculate_available_space()

        if self.total_quantity > available_space['max_quantity']:
            return None

        cells = []
        remaining_quantity = self.total_quantity

        for rack in available_space['sorted_racks']:
            if remaining_quantity <= 0:
                break

            existing_placements = rack.product_placements.filter(
                product=self.product,
                batch_number=self.batch_number,
            )

            for placement in existing_placements:
                if remaining_quantity <= 0:
                    break

                max_units_per_cell = self._calculate_max_units_per_cell(rack)
                available_space = max_units_per_cell - placement.quantity

                if available_space > 0:
                    add_quantity = min(available_space, remaining_quantity)

                    cells.append(
                        {
                            'address': placement.cell,
                            'quantity': add_quantity,
                            'placement_id': placement.id,
                        }
                    )

                    remaining_quantity -= add_quantity

            for cell in rack.free_cells:
                if remaining_quantity <= 0:
                    break

                if any(cell in item for item in cells):
                    continue

                max_units = self._calculate_max_units_per_cell(rack)
                units_to_place = min(max_units, remaining_quantity)

                if units_to_place > 0:
                    cells.append(
                        {
                            'address': cell,
                            'quantity': units_to_place,
                            'placement_id': None,
                        }
                    )
                    remaining_quantity -= units_to_place

        if remaining_quantity > 0:
            return None

        return cells

    def pick_product_from_cells(self) -> list[dict] | None:
        total_available_quantity = (
            ProductPlacement.objects.filter(product=self.product).aggregate(
                total=Sum('quantity')
            )['total']
            or 0
        )

        if self.total_quantity > total_available_quantity:
            return None

        placements = ProductPlacement.objects.filter(product=self.product).order_by(
            'created_at', 'batch_number'
        )

        cells = []
        remaining_quantity = self.total_quantity

        for placement in placements:
            if remaining_quantity <= 0:
                break

            available_quantity = min(placement.quantity, remaining_quantity)

            if available_quantity > 0:
                cells.append(
                    {
                        'address': placement.cell,
                        'quantity': available_quantity,
                        'batch_number': placement.batch_number,
                        'placement_id': placement.id,
                    }
                )

                remaining_quantity -= available_quantity

        if remaining_quantity == 0:
            return cells

        return None

    def _product_fits_in_cell(self, rack: Rack) -> bool:
        return (
            self.product.length <= rack.cell_length
            and self.product.width <= rack.cell_width
            and self.product.height <= rack.cell_height
            and self.product.weight <= rack.cell_max_weight
        )

    def _calculate_max_units_per_cell(self, rack: Rack) -> int:
        if not self._product_fits_in_cell(rack):
            return 0

        max_layers = int(rack.cell_height / self.product.height)

        max_units_per_length = int(rack.cell_length / self.product.length)
        max_units_per_width = int(rack.cell_width / self.product.width)
        max_units_per_layer = max_units_per_length * max_units_per_width

        max_units_by_size = max_layers * max_units_per_layer
        max_units_by_weight = int(rack.cell_max_weight / self.product.weight)

        return min(max_units_by_size, max_units_by_weight)

    def _calculate_rack_suitability_score(
        self,
        rack: Rack,
        max_units_per_cell: int,
    ) -> float:
        # Коэффициент заполнения ячейки одним товаром
        volume_fill_ratio = min(self.product.volume / rack.cell_volume, 1.0)

        # Коэффициент заполнения ячейки при максимальном количестве товаров
        max_volume_fill_ratio = min(
            (self.product.volume * max_units_per_cell) / rack.cell_volume, 1.0
        )

        # Базовый коэффициент эффективности использования объема
        # Учитывается как заполнение одним товаром, так и максимальное заполнение
        volume_efficiency = (volume_fill_ratio + max_volume_fill_ratio) / 2

        # Коэффициент количества товаров в ячейке
        if max_units_per_cell == 1:
            quantity_factor = 0.5
        else:
            # Используем логарифм для сглаживания влияния количества
            quantity_factor = min(0.5 + (max_units_per_cell**0.5) / 10, 1.0)

        final_score = volume_efficiency * 0.5 + quantity_factor * 0.5

        return max(0.1, min(1.0, final_score))

    def _calculate_available_space(self) -> dict:
        racks = Rack.objects.filter(is_active=True)
        available_racks_info = []
        max_quantity = 0

        for rack in racks:
            if not self._product_fits_in_cell(rack) or rack.free_cells_count == 0:
                continue

            max_units_per_cell = self._calculate_max_units_per_cell(rack)
            max_units_on_rack = rack.free_cells_count * max_units_per_cell
            score = self._calculate_rack_suitability_score(rack, max_units_per_cell)

            available_racks_info.append(
                {
                    'rack': rack,
                    'score': score,
                }
            )

            max_quantity += max_units_on_rack

        available_racks_info.sort(key=lambda x: x['score'], reverse=True)
        sorted_racks = [item['rack'] for item in available_racks_info]

        return {
            'sorted_racks': sorted_racks,
            'max_quantity': max_quantity,
        }
