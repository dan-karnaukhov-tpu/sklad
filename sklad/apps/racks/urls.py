from django.urls import path

from .views import RackDetailView, RackListView

app_name = 'racks'

urlpatterns = [
    path('racks/', RackListView.as_view(), name='rack_list'),
    path('racks/<int:rack_id>/', RackDetailView.as_view(), name='rack_detail'),
]
