from rest_framework import viewsets
from .models import Slot
from .serializers import SlotSerializer


class SlotViewSet(viewsets.ModelViewSet):
    queryset = Slot.objects.all().order_by("slot_code")
    serializer_class = SlotSerializer
