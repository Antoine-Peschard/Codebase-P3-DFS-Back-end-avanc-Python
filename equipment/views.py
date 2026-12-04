from rest_framework import generics

from .models import Equipment
from .serializers import EquipmentSerializer
from .services import EquipmentService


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