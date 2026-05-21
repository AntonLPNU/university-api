from rest_framework import serializers

from .models import (
    Car,
    Client,
    OrderAudit,
    OrderSparePart,
    PerformedWork,
    ServiceOrder,
    SparePart,
)


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = "__all__"


class CarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Car
        fields = "__all__"


class ServiceOrderSerializer(serializers.ModelSerializer):
    calculated_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = ServiceOrder
        fields = "__all__"


class PerformedWorkSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerformedWork
        fields = "__all__"


class SparePartSerializer(serializers.ModelSerializer):
    class Meta:
        model = SparePart
        fields = "__all__"


class OrderSparePartSerializer(serializers.ModelSerializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = OrderSparePart
        fields = "__all__"

    def validate(self, attrs):
        part = attrs.get("part") or getattr(self.instance, "part", None)
        quantity = attrs.get("quantity") or getattr(self.instance, "quantity", None)

        if part and quantity and quantity > part.stock_quantity:
            raise serializers.ValidationError(
                {"quantity": "Not enough spare parts in stock for this order item."}
            )

        return attrs


class OrderAuditSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderAudit
        fields = "__all__"


class ActiveOrderSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source="car.client.full_name", read_only=True)
    brand = serializers.CharField(source="car.brand", read_only=True)
    model = serializers.CharField(source="car.model", read_only=True)
    license_plate = serializers.CharField(source="car.license_plate", read_only=True)
    total = serializers.DecimalField(source="calculated_total", max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = ServiceOrder
        fields = ["order_id", "client_name", "brand", "model", "license_plate", "status", "total"]
