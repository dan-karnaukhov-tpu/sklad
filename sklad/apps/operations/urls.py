from django.urls import path
from django.views.generic import RedirectView

from .views import (
    ArrivalCreateView,
    OperationDetailView,
    OperationListView,
    PlacementCheckView,
    ShipmentCreateView,
)

app_name = 'operations'

urlpatterns = [
    path('', RedirectView.as_view(url='operations/', permanent=True)),
    path('operations/', OperationListView.as_view(), name='operation_list'),
    path('operations/arrival', ArrivalCreateView.as_view(), name='arrival'),
    path('operations/shipment', ShipmentCreateView.as_view(), name='shipment'),
    path(
        'operations/placement-check',
        PlacementCheckView.as_view(),
        name='placement_check',
    ),
    path(
        'operations/<int:operation_id>/',
        OperationDetailView.as_view(),
        name='operation_detail',
    ),
]
