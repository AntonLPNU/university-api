from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CarViewSet,
    ClientViewSet,
    OrderAuditViewSet,
    OrderSparePartViewSet,
    PerformedWorkViewSet,
    ServiceOrderViewSet,
    SparePartViewSet,
)

router = DefaultRouter()
router.register(r"clients", ClientViewSet)
router.register(r"cars", CarViewSet)
router.register(r"orders", ServiceOrderViewSet)
router.register(r"performed-works", PerformedWorkViewSet)
router.register(r"spare-parts", SparePartViewSet)
router.register(r"order-spare-parts", OrderSparePartViewSet)
router.register(r"order-audit", OrderAuditViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
