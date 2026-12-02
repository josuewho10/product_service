# 🐳 Product Service - Django REST API Contenerizada

Microservicio de gestión de productos desarrollado con **Django 5.x** y **Django REST Framework**, contenerizado mediante **Docker** y **Docker Compose**. Implementa buenas prácticas de seguridad y despliegue, como usuario no-root, construcción multi-stage, gestión de variables de entorno y persistencia de datos, siguiendo los principios de una arquitectura de microservicios.

---

## 📋 Tabla de contenidos

- [Arquitectura](#-arquitectura)
- [Requisitos](#-requisitos)
- [Instalación y despliegue](#-instalación-y-despliegue)
- [Endpoints disponibles](#-endpoints-disponibles)
- [Decisiones técnicas](#-decisiones-técnicas)
- [Comandos útiles](#-comandos-útiles)
- [Estructura del proyecto](#-estructura-del-proyecto)
- [Seguridad](#-seguridad)
- [Autor](#-autor)

---

## 🏗️ Arquitectura

La aplicación está compuesta por dos servicios principales que se comunican mediante una red interna de Docker.

```text
                 ┌──────────────────────────────────────┐
                 │          Docker Network              │
                 │         product_network              │
                 │                                      │
                 │  ┌────────────────┐  ┌─────────────┐ │
                 │  │  Servicio WEB  │  │ Servicio DB │ │
                 │  │                │  │             │ │
                 │  │ Django +       │  │ PostgreSQL  │ │
                 │  │ Gunicorn       │──▶│ 15 Alpine   │ │
                 │  │                │  │             │ │
                 │  │ Puerto: 8000   │  │ Puerto: 5432│ │
                 │  │ Usuario: django│  │             │ │
                 │  └────────────────┘  └─────────────┘ │
                 │                            │         │
                 │                     ┌──────▼──────┐  │
                 │                     │   Volumen   │  │
                 │                     │ postgres_data│ │
                 │                     └─────────────┘  │
                 └──────────────┬───────────────────────┘
                                │
                                ▼
                       http://localhost:8000
```

### Servicios

| Servicio | Descripción                                                                                   |
| -------- | --------------------------------------------------------------------------------------------- |
| **web**  | Aplicación Django ejecutada con Gunicorn (3 workers). Utiliza una imagen Docker multi-stage.  |
| **db**   | Base de datos PostgreSQL 15 Alpine con almacenamiento persistente mediante un volumen Docker. |

---

## 🛠️ Requisitos

Antes de ejecutar el proyecto, asegúrate de contar con las siguientes herramientas:

- Docker Desktop (última versión estable).
- Docker Compose v2 o superior.
- Git.
- Navegador web moderno.
- Postman o Insomnia (opcional, para probar la API).
- Python 3.11 o superior (solo para desarrollo local).

---

## 🚀 Instalación y despliegue

### 1. Clonar el repositorio

```bash
git clone https://github.com/josuewho10/product_service.git
cd product_service
```

### 2. Configurar las variables de entorno

Copiar el archivo de configuración de ejemplo:

```bash
cp .env.example .env
```

Editar el archivo `.env` y establecer los valores correspondientes a la configuración de Django y PostgreSQL.

> ⚠️ **Importante:** El archivo `.env` contiene información sensible. No debe subirse al repositorio ni compartirse públicamente.

### 3. Construir y levantar los contenedores

Construir las imágenes y ejecutar los servicios en segundo plano:

```bash
docker compose up --build -d
```

Verificar el estado de los contenedores:

```bash
docker compose ps
```

Visualizar los registros del servicio web:

```bash
docker compose logs -f web
```

### 4. Crear un superusuario (opcional)

Para acceder al panel administrativo de Django:

```bash
docker compose exec web python manage.py createsuperuser
```

### 5. Acceder a la aplicación

Una vez iniciados los servicios, la API estará disponible en las siguientes direcciones:

| Servicio             | URL                                 |
| -------------------- | ----------------------------------- |
| API de productos     | http://localhost:8000/api/products/ |
| Health Check         | http://localhost:8000/api/health/   |
| Panel administrativo | http://localhost:8000/admin/        |

---

## 🔌 Endpoints disponibles

La API permite realizar operaciones CRUD (crear, consultar, actualizar y eliminar productos).

| Método   | Endpoint              | Descripción                                          | Autenticación |
| -------- | --------------------- | ---------------------------------------------------- | ------------- |
| `GET`    | `/api/products/`      | Listar productos (paginación de 10 registros).       | Pública       |
| `POST`   | `/api/products/`      | Registrar un nuevo producto.                         | Pública       |
| `GET`    | `/api/products/{id}/` | Obtener un producto por su ID.                       | Pública       |
| `PUT`    | `/api/products/{id}/` | Actualizar completamente un producto.                | Pública       |
| `PATCH`  | `/api/products/{id}/` | Actualizar parcialmente un producto.                 | Pública       |
| `DELETE` | `/api/products/{id}/` | Eliminar un producto.                                | Pública       |
| `GET`    | `/api/health/`        | Verificar el estado del servicio y la base de datos. | Pública       |

### Ejemplo de respuesta: Health Check

```json
{
  "status": "healthy",
  "service": "product_service",
  "database": "healthy"
}
```

### Ejemplo de respuesta: Listado de productos

```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Laptop Dell XPS",
      "price": "4500.00",
      "stock": 10,
      "category": "Electrónica",
      "created_at": "2026-12-02T18:50:11Z",
      "updated_at": "2026-12-02T18:50:11Z"
    }
  ]
}
```

---

## ⚙️ Decisiones técnicas

### 1. Construcción Multi-stage

Se implementó un Dockerfile con dos etapas de construcción:

- **Builder:** Instala las dependencias necesarias para compilar los paquetes, incluyendo `gcc` y `libpq-dev`.
- **Runtime:** Utiliza una imagen final más ligera, sin herramientas de compilación innecesarias.

**Beneficio:** Reduce el tamaño de la imagen final y disminuye la superficie de ataque.

### 2. Usuario no-root

El contenedor de Django se ejecuta utilizando un usuario sin privilegios administrativos denominado `django`, en lugar de `root`.

Esta configuración aplica el principio de mínimo privilegio y reduce los riesgos ante posibles vulnerabilidades de la aplicación.

### 3. Variables de entorno segregadas

Las credenciales y configuraciones sensibles no se almacenan directamente en el código fuente ni en el archivo `docker-compose.yml`.

Se utiliza un archivo `.env` para gestionar las variables de entorno, evitando exponer información confidencial en el repositorio.

### 4. Health Check en dos niveles

Se implementaron mecanismos para supervisar el estado de la aplicación:

- **Docker:** Utiliza la instrucción `HEALTHCHECK` para comprobar periódicamente la disponibilidad del servicio.
- **Aplicación:** El endpoint `/api/health/` verifica la conexión con PostgreSQL y devuelve el estado correspondiente.

Respuestas esperadas:

- `200 OK`: Servicio y base de datos disponibles.
- `503 Service Unavailable`: Error en la conexión con la base de datos.

### 5. Gunicorn como servidor WSGI

Se utiliza Gunicorn con 3 workers para ejecutar la aplicación Django.

A diferencia del servidor de desarrollo `runserver`, Gunicorn está diseñado para entornos de despliegue y permite gestionar múltiples solicitudes concurrentes.

### 6. Persistencia de datos con Docker Volumes

Se utiliza un volumen Docker denominado `postgres_data` para almacenar la información de PostgreSQL.

Esto permite conservar los datos incluso cuando los contenedores se detienen, reinician o se recrean.

### 7. Escalado horizontal

La configuración permite ejecutar múltiples instancias del servicio web mediante Docker Compose.

Para facilitar el escalado se consideran los siguientes aspectos:

- **Puertos dinámicos:** Se utiliza la configuración `ports: ["8000"]` para evitar conflictos al publicar múltiples instancias.
- **Nombres de contenedores:** No se establece un `container_name` fijo, permitiendo que Docker Compose genere nombres independientes.
- **Balanceo de carga:** En un entorno de producción se recomienda incorporar un balanceador como Nginx, Traefik o HAProxy para distribuir las solicitudes entre las diferentes instancias.

---

## 🖥️ Comandos útiles

### Gestión de contenedores

```bash
# Detener los contenedores sin eliminar los datos
docker compose down

# Detener los contenedores y eliminar los volúmenes
# ADVERTENCIA: esta operación elimina los datos de PostgreSQL
docker compose down -v

# Reconstruir las imágenes sin utilizar la caché
docker compose build --no-cache

# Construir y levantar nuevamente los servicios
docker compose up --build -d
```

### Escalado horizontal

```bash
# Ejecutar tres instancias del servicio web
docker compose up --scale web=3 -d
```

### Monitoreo y diagnóstico

```bash
# Consultar el estado de los contenedores
docker compose ps

# Visualizar los registros del servicio web
docker compose logs -f web

# Consultar el consumo de recursos
docker stats

# Verificar el usuario con el que se ejecuta Django
docker compose exec web whoami
```

### Acceso a los contenedores

```bash
# Acceder a la terminal del servicio web
docker compose exec web bash

# Acceder a la consola de PostgreSQL
docker compose exec db psql -U postgres_user -d productdb
```

---

## 📁 Estructura del proyecto

```text
product_service/
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── products/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── manage.py
├── requirements.txt
└── README.md
```

> La estructura mostrada es referencial. Puede variar según la organización real del proyecto.

---

## 🔐 Seguridad

El proyecto incorpora las siguientes medidas de seguridad:

- Ejecución del contenedor con un usuario no-root.
- Separación de las etapas de construcción y ejecución mediante Multi-stage Build.
- Gestión de credenciales mediante variables de entorno.
- Exclusión de archivos sensibles mediante `.gitignore` y `.dockerignore`.
- Persistencia de información mediante volúmenes Docker.
- Uso de una red interna para la comunicación entre servicios.
- Supervisión del estado de la aplicación y de la base de datos.

> **Recomendación:** Para un despliegue en producción se deben complementar estas medidas con HTTPS, autenticación y autorización de usuarios, gestión segura de secretos y configuración de `DEBUG=False`.

---

## 👨‍💻 Autor

**Josue Kennedy Yaranga Ruiz**

- **Universidad:** Universidad Nacional del Centro del Perú.
- **Facultad:** Ingeniería de Sistemas.
- **Asignatura:** Desarrollo de Aplicaciones Web (IS093A).
- **Práctica:** Semana 14 - Contenedorización de Aplicaciones Django.
- **Fecha:** 02/12/2026.

---

<p align="center">
  <strong>Desarrollado como parte de las prácticas académicas de Ingeniería de Sistemas - UNCP.</strong>
</p>
