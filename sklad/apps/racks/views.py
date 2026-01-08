from django.db.models import Q
from django.views.generic import DetailView, ListView

from .models import Rack


class RackListView(ListView):
    paginate_by = 10
    template_name = 'racks/rack_list.html'

    def get_queryset(self):
        queryset = (
            Rack.objects.select_related('zone')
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
                queryset = queryset.filter(zone__code__icontains=zone_code, code__icontains=rack_code)
            else:
                queryset = queryset.filter(Q(code__icontains=search_param) | Q(zone__code__icontains=search_param))

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_param'] = self.request.GET.get('search', '')
        return context


class RackDetailView(DetailView):
    pk_url_kwarg = 'rack_id'
    template_name = 'racks/rack_detail.html'

    def get_queryset(self):
        return Rack.objects.select_related('zone')
