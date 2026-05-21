# STO Service Database API

Проєкт бази даних та REST API для СТО за лабораторними роботами з ОБД.

## Основні сутності

- `clients` - клієнти СТО.
- `cars` - автомобілі клієнтів.
- `orders` - замовлення на ремонт або обслуговування.
- `performed_works` - виконані роботи.
- `spare_parts` - склад запчастин.
- `order_spare_parts` - використані запчастини у замовленнях.
- `order_audit` - аудит зміни статусу замовлень.

## API

Базовий шлях: `/api/`

- `/api/clients/`
- `/api/cars/`
- `/api/orders/`
- `/api/orders/active/`
- `/api/orders/{id}/details/`
- `/api/orders/{id}/status/`
- `/api/performed-works/`
- `/api/spare-parts/`
- `/api/order-spare-parts/`
- `/api/order-audit/`

## Запуск

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_sto --clear
python manage.py runserver
```

Параметри PostgreSQL можна задати через `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.

SQL-скрипти зі звітів лежать у `database/`.
