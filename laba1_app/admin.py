from django.contrib import admin

from .models import (
    Car,
    Client,
    OrderAudit,
    OrderSparePart,
    PerformedWork,
    ServiceOrder,
    SparePart,
)


admin.site.register(Client)
admin.site.register(Car)
admin.site.register(ServiceOrder)
admin.site.register(PerformedWork)
admin.site.register(SparePart)
admin.site.register(OrderSparePart)
admin.site.register(OrderAudit)
