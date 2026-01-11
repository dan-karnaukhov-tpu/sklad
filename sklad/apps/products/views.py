from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce
from django.views.generic import DetailView, ListView

from .models import Category, Product


class CategoryListView(LoginRequiredMixin, ListView):
    paginate_by = 10
    template_name = 'products/category_list.html'

    def get_queryset(self):
        queryset = (
            Category.objects.annotate(
                product_count=Count('products'),
            )
            .only('name', 'description')
            .order_by('name')
        )

        search_param = self.request.GET.get('search', '').strip()

        if search_param:
            queryset = queryset.filter(name__icontains=search_param)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_param'] = self.request.GET.get('search', '')
        return context


class ProductListView(LoginRequiredMixin, ListView):
    paginate_by = 10
    template_name = 'products/product_list.html'

    def get_queryset(self):
        queryset = (
            Product.objects.select_related('category')
            .annotate(total_quantity=Coalesce(Sum('placements__quantity'), 0))
            .only(
                'name',
                'sku',
                'length',
                'width',
                'height',
                'weight',
                'category__name',
            )
            .order_by('name')
        )

        search_param = self.request.GET.get('search', '').strip()

        if search_param:
            queryset = queryset.filter(
                Q(name__icontains=search_param) | Q(sku__icontains=search_param)
            )

        category_param = self.request.GET.get('category', '').strip()

        if category_param:
            queryset = queryset.filter(category__slug=category_param)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['categories'] = (
            Category.objects.all()
            .only(
                'name',
                'slug',
            )
            .order_by('name')
        )

        context['search_param'] = self.request.GET.get('search', '')
        context['category_param'] = self.request.GET.get('category', '')

        return context


class ProductDetailView(LoginRequiredMixin, DetailView):
    pk_url_kwarg = 'product_id'
    template_name = 'products/product_detail.html'

    def get_queryset(self):
        return (
            Product.objects.select_related('category')
            .annotate(total_quantity=Coalesce(Sum('placements__quantity'), 0))
            .only(
                'name',
                'sku',
                'description',
                'image',
                'length',
                'width',
                'height',
                'weight',
                'category__name',
            )
        )
