from django.contrib.auth import get_user_model
from django.test import TestCase

from ..products.models import Category, Product
from ..racks.models import Rack, Zone
from .models import ProductPlacement
from .services import ProductPlacementService

User = get_user_model()


class ProductPlacementServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',  # noqa: S106
        )

        self.category = Category.objects.create(
            name='Тестовая категория',
            slug='test-category',
        )

        self.product = Product.objects.create(
            name='Тестовый товар',
            sku='test-product',
            length=10.0,
            width=10.0,
            height=10.0,
            weight=1.0,
            category=self.category,
        )

        self.zone = Zone.objects.create(code='Д')

        self.rack = Rack.objects.create(
            code='01',
            zone=self.zone,
            length=2.0,
            width=1.0,
            height=2.0,
            weight=1000.0,
            rows=3,
            cells_per_row=10,
            cell_length=50.0,
            cell_width=50.0,
            cell_height=50.0,
            cell_max_weight=100.0,
        )

    def test_can_place_product_success(self):
        service = ProductPlacementService(
            product=self.product,
            quantity=100,
            batch_number=None,
        )

        self.assertTrue(service.can_place_product())

    def test_can_place_product_failure(self):
        service = ProductPlacementService(
            product=self.product,
            quantity=5000,
            batch_number=None,
        )

        self.assertFalse(service.can_place_product())

    def test_product_fits_in_cell(self):
        service = ProductPlacementService(
            product=self.product,
            quantity=10,
            batch_number=None,
        )

        self.assertTrue(service._product_fits_in_cell(self.rack))

    def test_product_does_not_fit_in_cell(self):
        large_product = Product.objects.create(
            name='Большой товар',
            sku='large-product',
            length=60.0,
            width=10.0,
            height=10.0,
            weight=1.0,
            category=self.category,
        )

        service = ProductPlacementService(
            product=large_product,
            quantity=10,
            batch_number=None,
        )

        self.assertFalse(service._product_fits_in_cell(self.rack))

    def test_calculate_max_units_per_cell(self):
        service = ProductPlacementService(
            product=self.product,
            quantity=10,
            batch_number=None,
        )

        max_units = service._calculate_max_units_per_cell(self.rack)

        self.assertEqual(max_units, 100)

    def test_place_product_in_cells_success(self):
        service = ProductPlacementService(
            product=self.product,
            quantity=50,
            batch_number='001',
        )

        cells = service.place_product_in_cells()

        self.assertIsNotNone(cells)
        self.assertGreater(len(cells), 0)

        for cell in cells:
            self.assertIn('address', cell)
            self.assertIn('quantity', cell)
            self.assertIn('placement_id', cell)
            self.assertTrue(cell['quantity'] > 0)

    def test_pick_product_from_cells_success(self):
        placement = ProductPlacement.objects.create(
            product=self.product,
            rack=self.rack,
            cell='Д-01-01',
            batch_number='001',
            quantity=100,
        )

        service = ProductPlacementService(
            product=self.product,
            quantity=30,
            batch_number=None,
        )

        cells = service.pick_product_from_cells()

        self.assertIsNotNone(cells)
        self.assertEqual(len(cells), 1)

        self.assertEqual(cells[0]['address'], 'Д-01-01')
        self.assertEqual(cells[0]['quantity'], 30)
        self.assertEqual(cells[0]['batch_number'], '001')
        self.assertEqual(cells[0]['placement_id'], placement.id)

    def test_pick_product_from_cells_insufficient_quantity(self):
        ProductPlacement.objects.create(
            product=self.product,
            rack=self.rack,
            cell='Д-01-01',
            batch_number='001',
            quantity=10,
        )

        service = ProductPlacementService(
            product=self.product,
            quantity=50,
            batch_number=None,
        )

        cells = service.pick_product_from_cells()

        self.assertIsNone(cells)
