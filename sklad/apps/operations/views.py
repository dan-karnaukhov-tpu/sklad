from datetime import datetime

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, FormView, ListView

from ..racks.models import Rack
from .forms import ArrivalForm, PlacementCheckForm, ShipmentForm
from .models import Operation, OperationDetail, ProductPlacement
from .services import ProductPlacementService


class OperationListView(LoginRequiredMixin, ListView):
    paginate_by = 10
    template_name = 'operations/operation_list.html'

    def get_queryset(self):
        queryset = (
            Operation.objects.select_related('product', 'operator')
            .prefetch_related('details')
            .order_by('-created_at')
        )

        search_param = self.request.GET.get('search', '').strip()

        if search_param:
            queryset = queryset.filter(
                Q(product__name__icontains=search_param)
                | Q(product__sku__icontains=search_param)
            )

        date_param = self.request.GET.get('date', '').strip()

        if date_param:
            date_obj = datetime.strptime(date_param, '%Y-%m-%d').date()
            queryset = queryset.filter(created_at__date=date_obj)

        type_param = self.request.GET.get('type', '').strip()

        if type_param:
            queryset = queryset.filter(type=type_param)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        for operation in context['page_obj']:
            if operation.type != 'arrival':
                seen = set()
                unique_batches = []

                for detail in operation.details.all():
                    if detail.batch_number and detail.batch_number not in seen:
                        seen.add(detail.batch_number)
                        unique_batches.append(detail.batch_number)

                operation.shipment_unique_batches = unique_batches
            else:
                operation.shipment_unique_batches = []

        context['search_param'] = self.request.GET.get('search', '')
        context['date_param'] = self.request.GET.get('date', '')
        context['type_param'] = self.request.GET.get('type', '')

        return context


class PlacementCheckView(LoginRequiredMixin, FormView):
    template_name = 'operations/operation_form.html'
    form_class = PlacementCheckForm
    success_url = reverse_lazy('operations:placement_check')

    def form_valid(self, form):
        product = form.cleaned_data['product']
        quantity = form.cleaned_data['quantity']

        placement_service = ProductPlacementService(
            product=product,
            quantity=quantity,
            batch_number=None,
        )

        can_place = placement_service.can_place_product()

        if can_place:
            messages.success(self.request, 'Товар можно разместить на складе.')
        else:
            messages.error(self.request, 'Товар нельзя разместить на складе.')

        return self.render_to_response(self.get_context_data(form=form))


class OperationCreateMixin:
    model = Operation
    template_name = 'operations/operation_form.html'

    def get_success_url(self):
        kwargs = {'operation_id': self.object.id}
        return reverse('operations:operation_detail', kwargs=kwargs)


class ArrivalCreateView(LoginRequiredMixin, OperationCreateMixin, CreateView):
    form_class = ArrivalForm

    def form_valid(self, form):
        form.instance.type = 'arrival'
        form.instance.operator = self.request.user

        product = form.cleaned_data['product']
        quantity = form.cleaned_data['quantity']
        batch_number = form.cleaned_data['batch_number']

        placement_service = ProductPlacementService(
            product=product,
            quantity=quantity,
            batch_number=batch_number,
        )

        cells = placement_service.place_product_in_cells()

        if cells is None:
            messages.error(self.request, 'Для товара нет места на складе.')
            return self.form_invalid(form)

        self.object = form.save()

        for cell in cells:
            OperationDetail.objects.create(
                operation=self.object,
                cell=cell['address'],
                quantity=cell['quantity'],
                batch_number='',
            )

        for cell in cells:
            if cell['placement_id'] is not None:
                placement = ProductPlacement.objects.get(id=cell['placement_id'])
                placement.quantity += cell['quantity']
                placement.save()
            else:
                parts = cell['address'].split('-')
                rack = Rack.objects.get(zone__code=parts[0], code=parts[1])

                ProductPlacement.objects.create(
                    rack=rack,
                    cell=cell['address'],
                    product=self.object.product,
                    batch_number=self.object.batch_number,
                    quantity=cell['quantity'],
                )

        return HttpResponseRedirect(self.get_success_url())


class ShipmentCreateView(LoginRequiredMixin, OperationCreateMixin, CreateView):
    form_class = ShipmentForm

    def form_valid(self, form):
        form.instance.type = 'shipment'
        form.instance.operator = self.request.user

        product = form.cleaned_data['product']
        quantity = form.cleaned_data['quantity']

        placement_service = ProductPlacementService(
            product=product,
            quantity=quantity,
            batch_number=None,
        )

        cells = placement_service.pick_product_from_cells()

        if cells is None:
            messages.error(self.request, 'Не хватает товара для выдачи.')
            return self.form_invalid(form)

        self.object = form.save()

        for cell in cells:
            OperationDetail.objects.create(
                operation=self.object,
                cell=cell['address'],
                quantity=cell['quantity'],
                batch_number=cell['batch_number'],
            )

        for cell in cells:
            placement = ProductPlacement.objects.get(id=cell['placement_id'])

            if placement.quantity == cell['quantity']:
                placement.delete()
            else:
                placement.quantity -= cell['quantity']
                placement.save()

        return HttpResponseRedirect(self.get_success_url())


class OperationDetailView(LoginRequiredMixin, DetailView):
    model = Operation
    pk_url_kwarg = 'operation_id'
    template_name = 'operations/operation_detail.html'
