# IA: [build fallaba en psycopg2] → Solución manual: Se agregó `gcc` y 
# `libpq-dev` en el stage builder para compilar el driver de PostgreSQL, 
# y `libpq5` + `curl` en runtime para el healthcheck.
# =============================================================================
# STAGE 1: BUILDER - Instalación de dependencias
# =============================================================================
FROM python:3.11-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Dependencias del sistema para compilar psycopg2
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libpq-dev && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /build

# Copiar solo requirements.txt primero (aprovecha cache de capas)
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# =============================================================================
# STAGE 2: RUNTIME - Imagen final optimizada
# =============================================================================
FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=product_service.settings

# Solo dependencias de runtime (sin gcc para reducir tamaño)
RUN apt-get update && \
    apt-get install -y --no-install-recommends libpq5 curl && \
    rm -rf /var/lib/apt/lists/* && \
    groupadd -r django && \
    useradd -r -g django -d /app -s /sbin/nologin django

WORKDIR /app

# Copiar dependencias Python desde el builder
COPY --from=builder /install /usr/local

# Copiar código fuente (excluye lo definido en .dockerignore)
COPY . .

# Crear directorio de static y ajustar permisos
RUN mkdir -p /app/staticfiles && \
    chown -R django:django /app

# IA: [regla de seguridad] → Solución manual: Usuario no-root para cumplir 
# con la rúbrica de buenas prácticas de seguridad.
USER django

EXPOSE 8000

# Health check integrado en Docker
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD curl -f http://localhost:8000/api/health/ || exit 1

# IA: [producción] → Solución manual: Se usa gunicorn en lugar de runserver 
# porque runserver es solo para desarrollo y no es seguro ni performante en producción.
CMD ["gunicorn", "product_service.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120"]