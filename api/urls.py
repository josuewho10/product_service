from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet
from .health import HealthCheckView

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')

urlpatterns = [
    path('', include(router.urls)),
    path('health/', HealthCheckView.as_view(), name='health-check'),
]