from django.contrib import admin

from .models import Operation, OperationDetail, ProductPlacement


class ProductPlacementAdmin(admin.ModelAdmin):
    list_per_page = 10
    list_display = (
        'product',
        'batch_number',
        'quantity',
        'cell',
        'created_at',
    )
    search_fields = ('product', 'batch_number')


class OperationDetailInline(admin.TabularInline):
    model = OperationDetail
    extra = 1
    min_num = 1
    fields = ('cell', 'quantity')
    ordering = ('cell',)


class OperationAdmin(admin.ModelAdmin):
    list_per_page = 10
    list_display = (
        'type',
        'product',
        'batch_number',
        'quantity',
        'operator',
        'created_at',
    )
    search_fields = ('product', 'batch_number')
    inlines = [OperationDetailInline]


admin.site.register(ProductPlacement, ProductPlacementAdmin)
admin.site.register(Operation, OperationAdmin)
