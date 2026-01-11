from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce
from django.views.generic import DetailView, ListView

from .models import Rack


class RackListView(LoginRequiredMixin, ListView):
    paginate_by = 10
    template_name = 'racks/rack_list.html'

    def get_queryset(self):
        queryset = (
            Rack.objects.select_related('zone')
            .prefetch_related('product_placements', 'product_placements__product')
            .annotate(
                total_product_sku=Count('product_placements__product', distinct=True),
                total_product_quantity=Coalesce(Sum('product_placements__quantity'), 0),
            )
            .only(
                'code',
                'rows',
                'cells_per_row',
                'cell_length',
                'cell_width',
                'cell_height',
                'cell_max_weight',
                'is_active',
                'zone__code',
            )
            .order_by('zone__code', 'code')
        )

        search_param = self.request.GET.get('search', '').strip()

        if search_param:
            if '-' in search_param:
                zone_code, rack_code = search_param.split('-', 1)
                queryset = queryset.filter(
                    zone__code__icontains=zone_code, code__icontains=rack_code
                )
            else:
                queryset = queryset.filter(
                    Q(code__icontains=search_param)
                    | Q(zone__code__icontains=search_param)
                )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_param'] = self.request.GET.get('search', '')
        return context


class RackDetailView(LoginRequiredMixin, DetailView):
    pk_url_kwarg = 'rack_id'
    template_name = 'racks/rack_detail.html'

    def get_queryset(self):
        return (
            Rack.objects.select_related('zone')
            .prefetch_related('product_placements', 'product_placements__product')
            .annotate(
                total_product_quantity=Coalesce(Sum('product_placements__quantity'), 0),
            )
        )
