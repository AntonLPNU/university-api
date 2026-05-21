# Generated for the STO service database API.

from decimal import Decimal

import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


TRIGGERS_AND_FUNCTIONS_SQL = """
CREATE OR REPLACE FUNCTION check_part_stock_fn()
RETURNS TRIGGER AS $$
DECLARE
    current_stock INT;
BEGIN
    SELECT stock_quantity INTO current_stock
    FROM spare_parts
    WHERE part_id = NEW.part_id;

    IF current_stock IS NULL THEN
        RAISE EXCEPTION 'Spare part % was not found', NEW.part_id;
    END IF;

    IF current_stock < NEW.quantity THEN
        RAISE EXCEPTION 'Not enough spare parts in stock. Available: %, requested: %', current_stock, NEW.quantity;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION decrease_part_stock_fn()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE spare_parts
    SET stock_quantity = stock_quantity - NEW.quantity
    WHERE part_id = NEW.part_id;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION audit_order_status_fn()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.status IS DISTINCT FROM NEW.status THEN
        INSERT INTO order_audit(order_id, old_status, new_status, note)
        VALUES (NEW.order_id, OLD.status, NEW.status, 'Order status changed');
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION order_total(p_order_id INT)
RETURNS NUMERIC AS $$
DECLARE
    total NUMERIC;
BEGIN
    SELECT
        COALESCE((SELECT SUM(price) FROM performed_works WHERE order_id = p_order_id), 0)
        +
        COALESCE((SELECT SUM(quantity * sale_price) FROM order_spare_parts WHERE order_id = p_order_id), 0)
    INTO total;

    RETURN total;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION order_details(p_order_id INT)
RETURNS TABLE(item_type TEXT, item_name TEXT, qty NUMERIC, amount NUMERIC) AS $$
BEGIN
    RETURN QUERY
    SELECT 'work', w.work_name, w.labor_hours, w.price
    FROM performed_works w
    WHERE w.order_id = p_order_id
    UNION ALL
    SELECT 'part', p.part_name, osp.quantity::NUMERIC, osp.quantity * osp.sale_price
    FROM order_spare_parts osp
    JOIN spare_parts p ON osp.part_id = p.part_id
    WHERE osp.order_id = p_order_id;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE VIEW active_orders_view AS
SELECT
    o.order_id,
    c.full_name,
    car.brand,
    car.model,
    car.license_plate,
    o.status,
    order_total(o.order_id) AS total
FROM orders o
JOIN cars car ON o.car_id = car.car_id
JOIN clients c ON car.client_id = c.client_id
WHERE o.status IN ('new', 'in_progress');

CREATE TRIGGER trg_check_part_stock
BEFORE INSERT ON order_spare_parts
FOR EACH ROW
EXECUTE FUNCTION check_part_stock_fn();

CREATE TRIGGER trg_decrease_part_stock
AFTER INSERT ON order_spare_parts
FOR EACH ROW
EXECUTE FUNCTION decrease_part_stock_fn();

CREATE TRIGGER trg_audit_order_status
AFTER UPDATE OF status ON orders
FOR EACH ROW
EXECUTE FUNCTION audit_order_status_fn();
"""


DROP_TRIGGERS_AND_FUNCTIONS_SQL = """
DROP TRIGGER IF EXISTS trg_audit_order_status ON orders;
DROP TRIGGER IF EXISTS trg_decrease_part_stock ON order_spare_parts;
DROP TRIGGER IF EXISTS trg_check_part_stock ON order_spare_parts;
DROP VIEW IF EXISTS active_orders_view;
DROP FUNCTION IF EXISTS order_details(INT);
DROP FUNCTION IF EXISTS order_total(INT);
DROP FUNCTION IF EXISTS audit_order_status_fn();
DROP FUNCTION IF EXISTS decrease_part_stock_fn();
DROP FUNCTION IF EXISTS check_part_stock_fn();
"""


def create_postgres_objects(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(TRIGGERS_AND_FUNCTIONS_SQL)


def drop_postgres_objects(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(DROP_TRIGGERS_AND_FUNCTIONS_SQL)


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Client",
            fields=[
                ("client_id", models.BigAutoField(primary_key=True, serialize=False)),
                ("full_name", models.CharField(max_length=120)),
                ("phone", models.CharField(max_length=20, unique=True)),
                ("email", models.EmailField(blank=True, max_length=120, null=True, unique=True)),
                ("address", models.CharField(blank=True, max_length=200)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"db_table": "clients", "ordering": ["client_id"]},
        ),
        migrations.CreateModel(
            name="SparePart",
            fields=[
                ("part_id", models.BigAutoField(primary_key=True, serialize=False)),
                ("part_name", models.CharField(max_length=120)),
                ("article", models.CharField(max_length=40, unique=True)),
                ("category", models.CharField(blank=True, max_length=60)),
                ("price", models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ("stock_quantity", models.PositiveIntegerField(default=0)),
                ("supplier", models.CharField(blank=True, max_length=120)),
            ],
            options={"db_table": "spare_parts", "ordering": ["part_id"]},
        ),
        migrations.CreateModel(
            name="Car",
            fields=[
                ("car_id", models.BigAutoField(primary_key=True, serialize=False)),
                ("brand", models.CharField(max_length=60)),
                ("model", models.CharField(max_length=60)),
                ("license_plate", models.CharField(max_length=20, unique=True)),
                ("vin", models.CharField(blank=True, max_length=30, null=True, unique=True)),
                (
                    "car_year",
                    models.PositiveIntegerField(
                        blank=True,
                        null=True,
                        validators=[
                            django.core.validators.MinValueValidator(1980),
                            django.core.validators.MaxValueValidator(2030),
                        ],
                    ),
                ),
                ("mileage", models.PositiveIntegerField(blank=True, null=True)),
                (
                    "client",
                    models.ForeignKey(
                        db_column="client_id",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="cars",
                        to="laba1_app.client",
                    ),
                ),
            ],
            options={"db_table": "cars", "ordering": ["car_id"]},
        ),
        migrations.CreateModel(
            name="ServiceOrder",
            fields=[
                ("order_id", models.BigAutoField(primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("planned_finish", models.DateField(blank=True, null=True)),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("new", "New"),
                            ("in_progress", "In progress"),
                            ("done", "Done"),
                            ("cancelled", "Cancelled"),
                        ],
                        default="new",
                        max_length=20,
                    ),
                ),
                ("problem_description", models.TextField()),
                ("total_amount", models.DecimalField(decimal_places=2, default=Decimal("0.00"), max_digits=10)),
                (
                    "car",
                    models.ForeignKey(
                        db_column="car_id",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="orders",
                        to="laba1_app.car",
                    ),
                ),
            ],
            options={"db_table": "orders", "ordering": ["order_id"]},
        ),
        migrations.CreateModel(
            name="OrderAudit",
            fields=[
                ("audit_id", models.BigAutoField(primary_key=True, serialize=False)),
                ("old_status", models.CharField(blank=True, max_length=20)),
                ("new_status", models.CharField(blank=True, max_length=20)),
                ("action_time", models.DateTimeField(auto_now_add=True)),
                ("note", models.TextField(blank=True)),
                (
                    "order",
                    models.ForeignKey(
                        blank=True,
                        db_column="order_id",
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="audit_records",
                        to="laba1_app.serviceorder",
                    ),
                ),
            ],
            options={"db_table": "order_audit", "ordering": ["audit_id"]},
        ),
        migrations.CreateModel(
            name="PerformedWork",
            fields=[
                ("work_id", models.BigAutoField(primary_key=True, serialize=False)),
                ("work_name", models.CharField(max_length=120)),
                ("mechanic_name", models.CharField(blank=True, max_length=100)),
                ("labor_hours", models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True)),
                ("price", models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True)),
                ("completed_at", models.DateField(blank=True, null=True)),
                (
                    "order",
                    models.ForeignKey(
                        db_column="order_id",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="performed_works",
                        to="laba1_app.serviceorder",
                    ),
                ),
            ],
            options={"db_table": "performed_works", "ordering": ["work_id"]},
        ),
        migrations.CreateModel(
            name="OrderSparePart",
            fields=[
                ("order_part_id", models.BigAutoField(primary_key=True, serialize=False)),
                ("quantity", models.PositiveIntegerField()),
                ("sale_price", models.DecimalField(decimal_places=2, max_digits=10)),
                (
                    "order",
                    models.ForeignKey(
                        db_column="order_id",
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="spare_parts",
                        to="laba1_app.serviceorder",
                    ),
                ),
                (
                    "part",
                    models.ForeignKey(
                        db_column="part_id",
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="order_items",
                        to="laba1_app.sparepart",
                    ),
                ),
            ],
            options={"db_table": "order_spare_parts", "ordering": ["order_part_id"]},
        ),
        migrations.AddIndex("Car", models.Index(fields=["client"], name="idx_cars_client_id")),
        migrations.AddIndex("Car", models.Index(fields=["license_plate"], name="idx_cars_license_plate")),
        migrations.AddIndex("ServiceOrder", models.Index(fields=["car"], name="idx_orders_car_id")),
        migrations.AddIndex("ServiceOrder", models.Index(fields=["status"], name="idx_orders_status")),
        migrations.AddIndex("PerformedWork", models.Index(fields=["order"], name="idx_works_order_id")),
        migrations.AddIndex("OrderSparePart", models.Index(fields=["order"], name="idx_order_parts_order_id")),
        migrations.AddIndex("OrderSparePart", models.Index(fields=["part"], name="idx_order_parts_part_id")),
        migrations.AddConstraint(
            "Car",
            models.CheckConstraint(
                condition=models.Q(("car_year__gte", 1980), ("car_year__lte", 2030)) | models.Q(("car_year__isnull", True)),
                name="chk_cars_year_range",
            ),
        ),
        migrations.AddConstraint(
            "Car",
            models.CheckConstraint(
                condition=models.Q(("mileage__gte", 0)) | models.Q(("mileage__isnull", True)),
                name="chk_cars_mileage_nonnegative",
            ),
        ),
        migrations.AddConstraint(
            "ServiceOrder",
            models.CheckConstraint(
                condition=models.Q(("status__in", ["new", "in_progress", "done", "cancelled"])),
                name="chk_orders_status",
            ),
        ),
        migrations.AddConstraint(
            "ServiceOrder",
            models.CheckConstraint(condition=models.Q(("total_amount__gte", 0)), name="chk_orders_total_nonnegative"),
        ),
        migrations.AddConstraint(
            "PerformedWork",
            models.CheckConstraint(
                condition=models.Q(("labor_hours__gte", 0)) | models.Q(("labor_hours__isnull", True)),
                name="chk_works_hours_nonnegative",
            ),
        ),
        migrations.AddConstraint(
            "PerformedWork",
            models.CheckConstraint(
                condition=models.Q(("price__gte", 0)) | models.Q(("price__isnull", True)),
                name="chk_works_price_nonnegative",
            ),
        ),
        migrations.AddConstraint(
            "SparePart",
            models.CheckConstraint(
                condition=models.Q(("price__gte", 0)) | models.Q(("price__isnull", True)),
                name="chk_parts_price_nonnegative",
            ),
        ),
        migrations.AddConstraint(
            "SparePart",
            models.CheckConstraint(condition=models.Q(("stock_quantity__gte", 0)), name="chk_parts_stock_nonnegative"),
        ),
        migrations.AddConstraint(
            "OrderSparePart",
            models.UniqueConstraint(fields=("order", "part"), name="uniq_order_spare_part"),
        ),
        migrations.AddConstraint(
            "OrderSparePart",
            models.CheckConstraint(condition=models.Q(("quantity__gt", 0)), name="chk_order_parts_quantity_positive"),
        ),
        migrations.AddConstraint(
            "OrderSparePart",
            models.CheckConstraint(
                condition=models.Q(("sale_price__gte", 0)),
                name="chk_order_parts_sale_price_nonnegative",
            ),
        ),
        migrations.RunPython(create_postgres_objects, reverse_code=drop_postgres_objects),
    ]
