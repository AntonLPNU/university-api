from django.db.models import Prefetch
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    Car,
    Client,
    OrderAudit,
    OrderSparePart,
    PerformedWork,
    ServiceOrder,
    SparePart,
)
from .serializers import (
    ActiveOrderSerializer,
    CarSerializer,
    ClientSerializer,
    OrderAuditSerializer,
    OrderSparePartSerializer,
    PerformedWorkSerializer,
    ServiceOrderSerializer,
    SparePartSerializer,
)


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer


class CarViewSet(viewsets.ModelViewSet):
    queryset = Car.objects.select_related("client")
    serializer_class = CarSerializer


class ServiceOrderViewSet(viewsets.ModelViewSet):
    queryset = ServiceOrder.objects.select_related("car", "car__client").prefetch_related(
        "performed_works",
        Prefetch("spare_parts", queryset=OrderSparePart.objects.select_related("part")),
    )
    serializer_class = ServiceOrderSerializer

    @action(detail=False, methods=["get"], url_path="active")
    def active(self, request):
        orders = self.get_queryset().filter(status__in=[ServiceOrder.STATUS_NEW, ServiceOrder.STATUS_IN_PROGRESS])
        serializer = ActiveOrderSerializer(orders, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"], url_path="details")
    def details(self, request, pk=None):
        order = self.get_object()
        works = [
            {
                "item_type": "work",
                "item_name": work.work_name,
                "qty": work.labor_hours,
                "amount": work.price,
            }
            for work in order.performed_works.all()
        ]
        parts = [
            {
                "item_type": "part",
                "item_name": item.part.part_name,
                "qty": item.quantity,
                "amount": item.amount,
            }
            for item in order.spare_parts.all()
        ]
        return Response(works + parts)

    @action(detail=True, methods=["put", "patch"], url_path="status")
    def set_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get("status")
        allowed_statuses = {choice[0] for choice in ServiceOrder.STATUS_CHOICES}

        if new_status not in allowed_statuses:
            return Response(
                {"status": f"Expected one of: {', '.join(sorted(allowed_statuses))}."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order.status = new_status
        order.save(update_fields=["status"])
        return Response(ServiceOrderSerializer(order).data)


class PerformedWorkViewSet(viewsets.ModelViewSet):
    queryset = PerformedWork.objects.select_related("order")
    serializer_class = PerformedWorkSerializer


class SparePartViewSet(viewsets.ModelViewSet):
    queryset = SparePart.objects.all()
    serializer_class = SparePartSerializer


class OrderSparePartViewSet(viewsets.ModelViewSet):
    queryset = OrderSparePart.objects.select_related("order", "part")
    serializer_class = OrderSparePartSerializer


class OrderAuditViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = OrderAudit.objects.select_related("order")
    serializer_class = OrderAuditSerializer
