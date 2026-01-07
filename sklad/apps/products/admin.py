from django.contrib import admin

from .models import Category, Product


class CategoryAdmin(admin.ModelAdmin):
    list_per_page = 10
    list_display = ('name', 'slug', 'description', 'created_at')
    search_fields = ('name', 'slug')


class ProductAdmin(admin.ModelAdmin):
    list_per_page = 10
    list_display = ('name', 'sku', 'weight', 'created_at')
    search_fields = ('name', 'sku')


admin.site.register(Category, CategoryAdmin)
admin.site.register(Product, ProductAdmin)
