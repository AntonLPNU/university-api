from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from laba1_app.models import (
    Car,
    Client,
    OrderSparePart,
    PerformedWork,
    ServiceOrder,
    SparePart,
)


class Command(BaseCommand):
    help = "Fill STO database with demo data from the lab reports"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        if options["clear"]:
            self._clear_data()

        clients = self._create_clients()
        cars = self._create_cars(clients)
        parts = self._create_spare_parts()
        orders = self._create_orders(cars)
        self._create_performed_works(orders)
        self._create_order_spare_parts(orders, parts)

        self.stdout.write(self.style.SUCCESS("STO database successfully seeded."))

    def _clear_data(self):
        OrderSparePart.objects.all().delete()
        PerformedWork.objects.all().delete()
        ServiceOrder.objects.all().delete()
        SparePart.objects.all().delete()
        Car.objects.all().delete()
        Client.objects.all().delete()

    def _create_clients(self):
        rows = [
            ("Петренко Іван", "+380671111111", "petrenko@gmail.com", "Львів, вул. Наукова 10"),
            ("Шевченко Олена", "+380672222222", "shevchenko@gmail.com", "Львів, вул. Городоцька 25"),
            ("Коваль Андрій", "+380673333333", "koval@gmail.com", "Львів, вул. Пасічна 14"),
            ("Мельник Марія", "+380674444444", "melnyk@gmail.com", "Львів, вул. Стрийська 50"),
            ("Бондар Роман", "+380675555555", "bondar@gmail.com", "Львів, вул. Шевченка 91"),
            ("Ткачук Назар", "+380676666666", "tkachuk@gmail.com", "Львів, вул. Кульпарківська 12"),
            ("Савчук Ірина", "+380677777777", "savchuk@gmail.com", "Львів, вул. Личаківська 7"),
            ("Олійник Тарас", "+380678888888", "oliynyk@gmail.com", "Львів, вул. Зелена 100"),
            ("Гнатюк Софія", "+380679999999", "hnatiuk@gmail.com", "Львів, вул. Франка 33"),
            ("Лисенко Павло", "+380630000000", "lysenko@gmail.com", "Львів, вул. Мазепи 5"),
        ]
        clients = [
            Client(full_name=full_name, phone=phone, email=email, address=address)
            for full_name, phone, email, address in rows
        ]
        Client.objects.bulk_create(clients)
        return list(Client.objects.order_by("client_id"))

    def _create_cars(self, clients):
        rows = [
            (1, "Toyota", "Corolla", "BC1111AA", "VINSTO000000001", 2018, 95000),
            (2, "Volkswagen", "Golf", "BC2222BB", "VINSTO000000002", 2016, 132000),
            (3, "Skoda", "Octavia", "BC3333CC", "VINSTO000000003", 2019, 87000),
            (4, "Ford", "Focus", "BC4444DD", "VINSTO000000004", 2015, 160000),
            (5, "Renault", "Megane", "BC5555EE", "VINSTO000000005", 2020, 72000),
            (6, "Hyundai", "Tucson", "BC6666FF", "VINSTO000000006", 2021, 52000),
            (7, "Nissan", "Qashqai", "BC7777GG", "VINSTO000000007", 2017, 118000),
            (8, "BMW", "X3", "BC8888HH", "VINSTO000000008", 2018, 99000),
            (9, "Audi", "A4", "BC9999II", "VINSTO000000009", 2014, 190000),
            (10, "Kia", "Sportage", "BC0000KK", "VINSTO000000010", 2022, 31000),
        ]
        cars = [
            Car(
                client=clients[client_number - 1],
                brand=brand,
                model=model,
                license_plate=license_plate,
                vin=vin,
                car_year=car_year,
                mileage=mileage,
            )
            for client_number, brand, model, license_plate, vin, car_year, mileage in rows
        ]
        Car.objects.bulk_create(cars)
        return list(Car.objects.order_by("car_id"))

    def _create_spare_parts(self):
        rows = [
            ("Масляний фільтр", "OF-100", "Фільтри", "250.00", 30, "AutoParts Lviv"),
            ("Повітряний фільтр", "AF-200", "Фільтри", "320.00", 25, "AutoParts Lviv"),
            ("Гальмівні колодки", "BP-300", "Гальма", "1450.00", 12, "BrakeMaster"),
            ("Свічка запалювання", "SP-400", "Двигун", "180.00", 40, "MotorLine"),
            ("Акумулятор 60Ah", "BAT-60", "Електрика", "3200.00", 8, "EnergyCar"),
            ("Ремінь ГРМ", "TB-500", "Двигун", "1200.00", 10, "MotorLine"),
            ("Амортизатор передній", "AM-700", "Підвіска", "2100.00", 6, "SuspensionPro"),
            ("Охолоджувальна рідина", "CL-1L", "Рідини", "160.00", 50, "ChemAuto"),
            ("Моторна олива 5W-30", "OIL-5W30", "Рідини", "550.00", 35, "OilTrade"),
            ("Лампа H7", "L-H7", "Електрика", "220.00", 20, "LightCar"),
        ]
        parts = [
            SparePart(
                part_name=part_name,
                article=article,
                category=category,
                price=Decimal(price),
                stock_quantity=stock_quantity,
                supplier=supplier,
            )
            for part_name, article, category, price, stock_quantity, supplier in rows
        ]
        SparePart.objects.bulk_create(parts)
        return list(SparePart.objects.order_by("part_id"))

    def _create_orders(self, cars):
        rows = [
            (1, "2026-03-10", "done", "Планове ТО, заміна оливи та фільтрів"),
            (2, "2026-03-11", "in_progress", "Стукіт у передній підвісці"),
            (3, "2026-03-12", "new", "Діагностика двигуна"),
            (4, "2026-03-13", "done", "Заміна гальмівних колодок"),
            (5, "2026-03-14", "cancelled", "Клієнт скасував запис"),
            (6, "2026-03-15", "done", "Заміна акумулятора"),
            (7, "2026-03-16", "in_progress", "Перевірка системи охолодження"),
            (8, "2026-03-17", "new", "Помилка електроніки"),
            (9, "2026-03-18", "done", "Комплексна діагностика перед продажем"),
            (10, "2026-03-19", "new", "Планове ТО після 30000 км"),
        ]
        orders = [
            ServiceOrder(
                car=cars[car_number - 1],
                planned_finish=planned_finish,
                status=status,
                problem_description=problem_description,
            )
            for car_number, planned_finish, status, problem_description in rows
        ]
        ServiceOrder.objects.bulk_create(orders)
        return list(ServiceOrder.objects.order_by("order_id"))

    def _create_performed_works(self, orders):
        rows = [
            (1, "Заміна оливи", "Козак Ігор", "1.00", "700.00", "2026-03-10"),
            (1, "Заміна фільтрів", "Козак Ігор", "0.50", "350.00", "2026-03-10"),
            (2, "Діагностика підвіски", "Мороз Олег", "1.20", "600.00", None),
            (3, "Комп'ютерна діагностика", "Білик Роман", "0.70", "500.00", None),
            (4, "Заміна гальмівних колодок", "Мороз Олег", "1.50", "900.00", "2026-03-13"),
            (6, "Заміна акумулятора", "Білик Роман", "0.40", "300.00", "2026-03-15"),
            (7, "Перевірка системи охолодження", "Козак Ігор", "1.00", "550.00", None),
            (8, "Перевірка електропроводки", "Білик Роман", "1.00", "650.00", None),
            (9, "Комплексна діагностика", "Мороз Олег", "2.00", "1200.00", "2026-03-18"),
            (10, "Планове ТО", "Козак Ігор", "1.30", "800.00", None),
        ]
        PerformedWork.objects.bulk_create(
            [
                PerformedWork(
                    order=orders[order_number - 1],
                    work_name=work_name,
                    mechanic_name=mechanic_name,
                    labor_hours=Decimal(labor_hours),
                    price=Decimal(price),
                    completed_at=completed_at,
                )
                for order_number, work_name, mechanic_name, labor_hours, price, completed_at in rows
            ]
        )

    def _create_order_spare_parts(self, orders, parts):
        rows = [
            (1, 1, 1, "250.00"),
            (1, 2, 1, "320.00"),
            (1, 9, 4, "550.00"),
            (4, 3, 1, "1450.00"),
            (6, 5, 1, "3200.00"),
            (7, 8, 2, "160.00"),
            (10, 1, 1, "250.00"),
            (10, 2, 1, "320.00"),
            (10, 9, 4, "550.00"),
            (8, 10, 2, "220.00"),
        ]
        for order_number, part_number, quantity, sale_price in rows:
            OrderSparePart.objects.create(
                order=orders[order_number - 1],
                part=parts[part_number - 1],
                quantity=quantity,
                sale_price=Decimal(sale_price),
            )
