from django.urls import path

from .views import CategoryListView, ProductDetailView, ProductListView

app_name = 'products'

urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='category_list'),
    path('products/', ProductListView.as_view(), name='product_list'),
    path(
        'products/<int:product_id>/',
        ProductDetailView.as_view(),
        name='product_detail',
    ),
]
