from django.urls import path

from .views import BorrowEquipmentView, EquipmentListView, ReturnEquipmentView

urlpatterns = [
    path("equipment/", EquipmentListView.as_view(), name="equipment-list"),
    path(
        "equipment/<int:equipment_id>/borrow/",
        BorrowEquipmentView.as_view(),
        name="equipment-borrow",
    ),
    path(
        "equipment/<int:equipment_id>/return/",
        ReturnEquipmentView.as_view(),
        name="equipment-return",
    ),
]
