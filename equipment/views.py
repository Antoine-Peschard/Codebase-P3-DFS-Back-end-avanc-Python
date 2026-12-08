from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework.response import Response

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


class BorrowEquipmentView(generics.GenericAPIView):
    serializer_class = BorrowRequestSerializer
    service = EquipmentService()

    @extend_schema(
            summary="Borrow an available equipment",
            request=BorrowRequestSerializer,
            responses={
                200: EquipmentSerializer,
                400: OpenApiResponse(
                    description="Invalid request, or the equipment is already borrowed."),
                404: OpenApiResponse(description="No equipment matches the given id."),
            },
    )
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

    @extend_schema(
            summary="Return a borrowed equipment",
            request=None,
            responses={
                200: EquipmentSerializer,
                400: OpenApiResponse(description="The equipment is already available."),
                404: OpenApiResponse(description="No equipment matches the given id."),
            },
    )
    def put(self, request, equipment_id):
        try:
            equipment = self.service.return_equipment(equipment_id)
        except EquipmentNotFoundError:
            return Response({"detail": "Error 404"}, status=status.HTTP_404_NOT_FOUND)
        except EquipmentAlreadyAvailableError:
            return Response({"detail": "Error 400"}, status=status.HTTP_400_BAD_REQUEST)

        return Response(EquipmentSerializer(equipment).data)