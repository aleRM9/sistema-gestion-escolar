# sistema-gestion-escolar

Sistema web de gestión escolar para la administración académica, control de notas, horarios y automatización de reportes. Desarrollado con **FastAPI**, **PostgreSQL**, **SQLAlchemy (async)** y **Docker Compose**.

---

## Estado actual

- **Infraestructura:** Contenerización con Docker Compose (`database`, `backend` y `frontend`).
- **Base de datos:** Esquema completo en `database/init.sql` (tablas, restricciones, vistas/triggers de auditoría y choques de horario).
- **Autenticación y roles:** OAuth2 Password Flow con JWT (`POST /auth/token`, `GET /auth/datos`) y control de acceso por `rol_id` (`1`, `2`, `3`).
- **Módulos API:** Autenticación, Materias, Inscripciones, Notas (promedio y boletín), Aulas, Horarios, Reportes y Healthcheck.
- **Frontend:** Estructura por definir servida con Nginx (`frontend/src/`).

---

## Requisitos

### Con Docker (Recomendado)
- Docker y Docker Compose

### En entorno local (Opcional)
- Python 3.12
- PostgreSQL 17

---

## Instalación y Arranque con Docker Compose

```bash
# 1. Configurar variables de entorno
copy .env.example .env          # Linux/Mac: cp .env.example .env
# Edita .env con POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB, DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD y DB_JWT_SECRET

# 2. Construir y levantar los contenedores (Base de datos, Backend y Frontend)
docker compose up -d --build

# 3. Verificar estado de los servicios
docker compose ps
```

- **Documentación interactiva (Swagger):** http://localhost:8000/docs
- **Estado de salud API + BD:** http://localhost:8000/health
- **Frontend:** http://localhost:3000

### Acceso rápido a PostgreSQL en Docker

```bash
docker exec -it liceo_db psql -U postgres -d gestion_escolar
```

> **Nota:** `database/init.sql` se ejecuta automáticamente la primera vez que se crea el volumen `postgres_data`. Si se necesita reiniciar la base de datos desde cero, ejecute `docker compose down -v` y vuelva a levantarla.

---

## Autenticación y Roles

Para ejecutar endpoints protegidos desde Swagger (`/docs`), primero inserta al menos un rol y un usuario (con contraseña hasheada en `bcrypt`) en PostgreSQL, y luego inicia sesión en el botón **Authorize** usando `username` (usuario o correo) y `password`.

| `rol_id` | Rol sugerido | Permisos principales |
|---|---|---|
| `1` | Administrador | Gestión de materias (`POST/PUT/DELETE`), consulta/borrado de inscripciones, `GET /auth/datos` |
| `2` | Profesor | Gestión de notas (`POST/GET {id}/PUT/DELETE`), consulta/borrado de inscripciones, `GET /auth/datos` |
| `3` | Secretaría | Gestión de inscripciones (`POST/GET {id}/PUT`), consulta de materias y notas/promedios/boletines |

---

## Endpoints Principales

| Recurso | Rutas |
|---|---|
| Salud | `GET /health` |
| Autenticación | `POST /auth/token`, `GET /auth/datos` |
| Materias | `POST/GET /materias/`, `GET/PUT/DELETE /materias/{id_materia}` |
| Inscripciones | `POST/GET /inscripciones/`, `GET/PUT/DELETE /inscripciones/{id_inscripcion}` |
| Notas | `POST/GET /notas/`, `GET/PUT/DELETE /notas/{id_notas}` |
| Promedio y Boletín | `GET /notas/promedio/{id_alumno}/{id_materia}?periodo=2025-2026`, `GET /notas/boletin/{id_alumno}?periodo=2025-2026` |
| Aulas | `POST/GET /aulas/`, `GET/PUT/DELETE /aulas/{aula_id}` |
| Horarios | `POST/GET /horarios/`, `GET/PUT/DELETE /horarios/{horario_id}` |
| Reportes | `GET /reportes/academico`, `GET /reportes/finanzas`, `GET/POST /reportes/cron/*` |

Sin `periodo`, el promedio y el boletín usan el periodo más reciente del alumno.  
Códigos de error estándar: `401` (no autenticado), `403` (sin permisos de rol), `404` (recurso no encontrado), `409` (duplicado o conflicto de integridad).

---

## Notas para el equipo

- **`database/init.sql`** es la fuente de verdad de la base de datos (incluye triggers y restricciones). Los modelos de `backend/models/` están alineados con este esquema.
- Las importaciones internas del backend usan rutas absolutas desde la raíz del paquete (`from backend.models...`, `from backend.controllers...`), por lo que el servidor debe ejecutarse siempre como `backend.main:app` desde la raíz del proyecto (o `/app` en Docker).
- **No** mergear la rama Frontend a develop hasta que las referencias a todos los formularios HTML y otros módulos estén completamente revisadas.