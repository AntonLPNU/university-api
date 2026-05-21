from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Car, Client, OrderSparePart, PerformedWork, ServiceOrder, SparePart


class StoApiTests(APITestCase):
    def setUp(self):
        self.client_record = Client.objects.create(
            full_name="Петренко Іван",
            phone="+380671111111",
            email="petrenko@gmail.com",
            address="Львів, вул. Наукова 10",
        )
        self.car = Car.objects.create(
            client=self.client_record,
            brand="Toyota",
            model="Corolla",
            license_plate="BC1111AA",
            vin="VINSTO000000001",
            car_year=2018,
            mileage=95000,
        )
        self.order = ServiceOrder.objects.create(
            car=self.car,
            planned_finish="2026-03-10",
            status=ServiceOrder.STATUS_IN_PROGRESS,
            problem_description="Планове ТО, заміна оливи та фільтрів",
        )
        self.part = SparePart.objects.create(
            part_name="Масляний фільтр",
            article="OF-100",
            category="Фільтри",
            price=Decimal("250.00"),
            stock_quantity=30,
            supplier="AutoParts Lviv",
        )
        PerformedWork.objects.create(
            order=self.order,
            work_name="Заміна оливи",
            mechanic_name="Козак Ігор",
            labor_hours=Decimal("1.00"),
            price=Decimal("700.00"),
            completed_at="2026-03-10",
        )
        OrderSparePart.objects.create(
            order=self.order,
            part=self.part,
            quantity=1,
            sale_price=Decimal("250.00"),
        )

    def test_active_orders_endpoint_returns_sto_summary(self):
        response = self.client.get(reverse("serviceorder-active"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["client_name"], "Петренко Іван")
        self.assertEqual(response.data[0]["license_plate"], "BC1111AA")
        self.assertEqual(response.data[0]["total"], "950.00")

    def test_order_status_endpoint_updates_status(self):
        response = self.client.patch(
            reverse("serviceorder-set-status", kwargs={"pk": self.order.pk}),
            {"status": ServiceOrder.STATUS_DONE},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, ServiceOrder.STATUS_DONE)

    def test_order_spare_part_rejects_quantity_greater_than_stock(self):
        item = OrderSparePart.objects.get(order=self.order, part=self.part)
        response = self.client.patch(
            reverse("ordersparepart-detail", kwargs={"pk": item.pk}),
            {"quantity": 999},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("quantity", response.data)
