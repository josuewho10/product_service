from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import connection
from django.db.utils import OperationalError


class HealthCheckView(APIView):
    """
    Endpoint /api/health/ que verifica el estado del servicio
    y la conexión a la base de datos PostgreSQL.

    Retorna 200 OK solo si la DB responde correctamente.
    Retorna 503 Service Unavailable si la DB está caída.
    """
    permission_classes = []  # Público, sin autenticación

    def get(self, request):
        db_status = "unhealthy"
        db_error = None

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            db_status = "healthy"
        except OperationalError as e:
            db_error = str(e)
            db_status = "unhealthy"

        overall_status = "healthy" if db_status == "healthy" else "unhealthy"
        http_status = (
            status.HTTP_200_OK
            if overall_status == "healthy"
            else status.HTTP_503_SERVICE_UNAVAILABLE
        )

        payload = {
            "status": overall_status,
            "service": "product_service",
            "database": db_status,
        }
        if db_error:
            payload["database_error"] = db_error

        return Response(payload, status=http_status)