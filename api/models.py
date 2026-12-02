from django.db import models


class Product(models.Model):
    """Modelo de Producto para la API."""
    name = models.CharField(
        max_length=200,
        verbose_name="Nombre del producto",
        help_text="Nombre único del producto"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Precio",
        help_text="Precio del producto en soles"
    )
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name="Stock disponible",
        help_text="Cantidad disponible en inventario"
    )
    category = models.CharField(
        max_length=100,
        verbose_name="Categoría",
        help_text="Categoría del producto"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Producto"
        verbose_name_plural = "Productos"

    def __str__(self):
        return f"{self.name} - {self.category}"