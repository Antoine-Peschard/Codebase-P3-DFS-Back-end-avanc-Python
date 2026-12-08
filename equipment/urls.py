from django.urls import path

from .views import BorrowEquipmentView, ReturnEquipmentView

urlpatterns = [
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
