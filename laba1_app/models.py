from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Client(models.Model):
    client_id = models.BigAutoField(primary_key=True)
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20, unique=True)
    email = models.EmailField(max_length=120, unique=True, null=True, blank=True)
    address = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "clients"
        ordering = ["client_id"]

    def __str__(self):
        return self.full_name


class Car(models.Model):
    car_id = models.BigAutoField(primary_key=True)
    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name="cars",
        db_column="client_id",
    )
    brand = models.CharField(max_length=60)
    model = models.CharField(max_length=60)
    license_plate = models.CharField(max_length=20, unique=True)
    vin = models.CharField(max_length=30, unique=True, null=True, blank=True)
    car_year = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1980), MaxValueValidator(2030)],
    )
    mileage = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = "cars"
        ordering = ["car_id"]
        indexes = [
            models.Index(fields=["client"], name="idx_cars_client_id"),
            models.Index(fields=["license_plate"], name="idx_cars_license_plate"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(car_year__gte=1980, car_year__lte=2030) | models.Q(car_year__isnull=True),
                name="chk_cars_year_range",
            ),
            models.CheckConstraint(
                condition=models.Q(mileage__gte=0) | models.Q(mileage__isnull=True),
                name="chk_cars_mileage_nonnegative",
            ),
        ]

    def __str__(self):
        return f"{self.brand} {self.model} ({self.license_plate})"


class ServiceOrder(models.Model):
    STATUS_NEW = "new"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_DONE = "done"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_NEW, "New"),
        (STATUS_IN_PROGRESS, "In progress"),
        (STATUS_DONE, "Done"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    order_id = models.BigAutoField(primary_key=True)
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name="orders",
        db_column="car_id",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    planned_finish = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    problem_description = models.TextField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        db_table = "orders"
        ordering = ["order_id"]
        indexes = [
            models.Index(fields=["car"], name="idx_orders_car_id"),
            models.Index(fields=["status"], name="idx_orders_status"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=["new", "in_progress", "done", "cancelled"]),
                name="chk_orders_status",
            ),
            models.CheckConstraint(
                condition=models.Q(total_amount__gte=0),
                name="chk_orders_total_nonnegative",
            ),
        ]

    @property
    def calculated_total(self):
        works_sum = self.performed_works.aggregate(total=models.Sum("price"))["total"] or Decimal("0.00")
        parts_sum = self.spare_parts.aggregate(total=models.Sum(models.F("quantity") * models.F("sale_price")))["total"]
        return works_sum + (parts_sum or Decimal("0.00"))

    def __str__(self):
        return f"Order #{self.order_id} - {self.status}"


class PerformedWork(models.Model):
    work_id = models.BigAutoField(primary_key=True)
    order = models.ForeignKey(
        ServiceOrder,
        on_delete=models.CASCADE,
        related_name="performed_works",
        db_column="order_id",
    )
    work_name = models.CharField(max_length=120)
    mechanic_name = models.CharField(max_length=100, blank=True)
    labor_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    completed_at = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "performed_works"
        ordering = ["work_id"]
        indexes = [
            models.Index(fields=["order"], name="idx_works_order_id"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(labor_hours__gte=0) | models.Q(labor_hours__isnull=True),
                name="chk_works_hours_nonnegative",
            ),
            models.CheckConstraint(
                condition=models.Q(price__gte=0) | models.Q(price__isnull=True),
                name="chk_works_price_nonnegative",
            ),
        ]

    def __str__(self):
        return self.work_name


class SparePart(models.Model):
    part_id = models.BigAutoField(primary_key=True)
    part_name = models.CharField(max_length=120)
    article = models.CharField(max_length=40, unique=True)
    category = models.CharField(max_length=60, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    stock_quantity = models.PositiveIntegerField(default=0)
    supplier = models.CharField(max_length=120, blank=True)

    class Meta:
        db_table = "spare_parts"
        ordering = ["part_id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gte=0) | models.Q(price__isnull=True),
                name="chk_parts_price_nonnegative",
            ),
            models.CheckConstraint(
                condition=models.Q(stock_quantity__gte=0),
                name="chk_parts_stock_nonnegative",
            ),
        ]

    def __str__(self):
        return f"{self.part_name} ({self.article})"


class OrderSparePart(models.Model):
    order_part_id = models.BigAutoField(primary_key=True)
    order = models.ForeignKey(
        ServiceOrder,
        on_delete=models.CASCADE,
        related_name="spare_parts",
        db_column="order_id",
    )
    part = models.ForeignKey(
        SparePart,
        on_delete=models.PROTECT,
        related_name="order_items",
        db_column="part_id",
    )
    quantity = models.PositiveIntegerField()
    sale_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = "order_spare_parts"
        ordering = ["order_part_id"]
        indexes = [
            models.Index(fields=["order"], name="idx_order_parts_order_id"),
            models.Index(fields=["part"], name="idx_order_parts_part_id"),
        ]
        constraints = [
            models.UniqueConstraint(fields=["order", "part"], name="uniq_order_spare_part"),
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="chk_order_parts_quantity_positive"),
            models.CheckConstraint(condition=models.Q(sale_price__gte=0), name="chk_order_parts_sale_price_nonnegative"),
        ]

    @property
    def amount(self):
        return self.quantity * self.sale_price

    def __str__(self):
        return f"{self.order} -> {self.part}"


class OrderAudit(models.Model):
    audit_id = models.BigAutoField(primary_key=True)
    order = models.ForeignKey(
        ServiceOrder,
        on_delete=models.CASCADE,
        related_name="audit_records",
        db_column="order_id",
        null=True,
        blank=True,
    )
    old_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20, blank=True)
    action_time = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True)

    class Meta:
        db_table = "order_audit"
        ordering = ["audit_id"]

    def __str__(self):
        return f"Audit #{self.audit_id}: {self.old_status} -> {self.new_status}"
