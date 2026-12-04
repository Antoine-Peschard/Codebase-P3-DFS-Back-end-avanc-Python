from django.db import transaction
from django.db.models import QuerySet
from django.utils import timezone

from .models import Equipment


class EquipmentNotFoundError(Exception):
    """Raised when no equipment matches the request ID."""


class EquipmentUnavailableError(Exception):
    """Raised when trying to borrow an equipment that is already borrowed."""


class EquipmentAlreadyAvailableError(Exception):
    """Raised when trying to return an equipment that is already available."""


class EquipmentService:
    def find_equipment(self, equipment_id: int) -> Equipment:
        """Return the equipment with the given id.

        Raises:
            EquipmentNotFoundError: if no equipment matches the given id.
        """
        try:
            return Equipment.objects.get(pk=equipment_id)
        except Equipment.DoesNotExist as exc:
            raise EquipmentNotFoundError from exc

    def list_equipment(self) -> QuerySet[Equipment]:
        """Return all equipments, ordered by category then name."""
        return Equipment.objects.all()

    @transaction.atomic
    def borrow_equipment(self, equipment_id: int, first_name: str, last_name: str) -> Equipment:
        """Borrow an available equipment for the given person.

        Stores the borrower's name and the borrowing date, and resets the return date.

        Raises:
            EquipmentNotFoundError: if no equipment matches the given id.
            EquipmentUnavailableError: if the equipment is already borrowed.
        """
        equipment = self.find_equipment(equipment_id)
        # An already borrowed equipment cannot be borrowed again
        if not equipment.is_available:
            raise EquipmentUnavailableError
        equipment.is_available = False
        equipment.borrower_first_name = first_name
        equipment.borrower_last_name = last_name
        equipment.returned_at = None
        equipment.borrowed_at = timezone.now()
        equipment.save()
        return equipment

    @transaction.atomic
    def return_equipment(self, equipment_id: int) -> Equipment:
        """Return an unavailable equipment.

        Erases the borrower's name, keeps the borrowing date and saves the returning date.

        Raises:
            EquipmentNotFoundError: if no equipment matches the given id.
            EquipmentAlreadyAvailableError: if the equipment is already available.
        """
        equipment = self.find_equipment(equipment_id)
        # An already returned equipment raises an error.
        if equipment.is_available:
            raise EquipmentAlreadyAvailableError
        equipment.is_available = True
        equipment.borrower_first_name = ""
        equipment.borrower_last_name = ""
        equipment.returned_at = timezone.now()
        equipment.save()
        return equipment
