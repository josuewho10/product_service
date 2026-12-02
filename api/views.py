from rest_framework import viewsets, status
from rest_framework.response import Response
from .models import Product
from .serializers import ProductSerializer


class ProductViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar productos (CRUD completo).

    list:   GET    /api/products/
    create: POST   /api/products/
    retrieve: GET  /api/products/{id}/
    update: PUT    /api/products/{id}/
    partial_update: PATCH /api/products/{id}/
    destroy: DELETE /api/products/{id}/
    """
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    lookup_field = 'id'