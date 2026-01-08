from django.contrib import admin

from .models import Rack, Zone


class ZoneAdmin(admin.ModelAdmin):
    list_per_page = 10
    list_display = ('code', 'is_active', 'created_at')
    list_editable = ('is_active',)
    search_fields = ('code',)


class RackAdmin(admin.ModelAdmin):
    list_per_page = 10
    list_display = (
        'address',
        'rows',
        'cells_per_row',
        'is_active',
        'created_at',
    )
    list_editable = ('is_active',)
    search_fields = ('address',)


admin.site.register(Zone, ZoneAdmin)
admin.site.register(Rack, RackAdmin)
