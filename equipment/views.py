from rest_framework import generics, status
from rest_framework.response import Response

from .models import Equipment
from .serializers import BorrowRequestSerializer, EquipmentSerializer
from .services import (
    EquipmentAlreadyAvailableError,
    EquipmentNotFoundError,
    EquipmentService,
    EquipmentUnavailableError,
)


class EquipmentListView(generics.ListAPIView):
    serializer_class = EquipmentSerializer
    service = EquipmentService()

    def get_queryset(self):
        return self.service.list_equipment()


class EquipmentDetailView(generics.GenericAPIView):
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer

    def put(self, request, equipment_id, action):
        return self.http_method_not_allowed(request)


class BorrowEquipmentView(generics.GenericAPIView):
    serializer_class = BorrowRequestSerializer
    service = EquipmentService()

    def put(self, request, equipment_id):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            equipment = self.service.borrow_equipment(
                equipment_id,
                serializer.validated_data["first_name"],
                serializer.validated_data["last_name"],
            )
        except EquipmentNotFoundError:
            return Response({"detail": "Error 404"}, status=status.HTTP_404_NOT_FOUND)
        except EquipmentUnavailableError:
            return Response({"detail": "Error 400"}, status=status.HTTP_400_BAD_REQUEST)

        return Response(EquipmentSerializer(equipment).data)


class ReturnEquipmentView(generics.GenericAPIView):
    serializer_class = EquipmentSerializer
    service = EquipmentService()

    def put(self, request, equipment_id):
        try:
            equipment = self.service.return_equipment(equipment_id)
        except EquipmentNotFoundError:
            return Response({"detail": "Error 404"}, status=status.HTTP_404_NOT_FOUND)
        except EquipmentAlreadyAvailableError:
            return Response({"detail": "Error 400"}, status=status.HTTP_400_BAD_REQUEST)

        return Response(EquipmentSerializer(equipment).data)