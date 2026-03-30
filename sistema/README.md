# Sistema de Mantenimiento Industrial

Aplicación web para registrar y gestionar mantenimientos de equipos industriales.

---

## Estructura del proyecto

```
sistema/
├── backend/
│   ├── main.py                    # Aplicación FastAPI + CORS + stats
│   ├── database.py                # Configuración SQLAlchemy + SQLite
│   ├── requirements.txt
│   ├── models/
│   │   ├── equipo.py
│   │   ├── tipo_mantenimiento.py
│   │   └── mantenimiento.py
│   ├── schemas/
│   │   ├── equipo.py
│   │   ├── tipo_mantenimiento.py
│   │   └── mantenimiento.py
│   └── routes/
│       ├── equipos.py
│       ├── tipos_mantenimiento.py
│       └── mantenimientos.py
└── frontend/
    ├── index.html
    ├── css/styles.css
    └── js/
        ├── api.js
        ├── equipos.js
        ├── tipos.js
        ├── mantenimientos.js
        ├── historial.js
        └── app.js
```

---

## Requisitos previos

- Python 3.10 o superior
- Navegador moderno (Chrome, Firefox, Edge)

---

## Instalación y ejecución

### 1. Instalar dependencias del backend

```bash
cd backend
pip install -r requirements.txt
```

### 2. Iniciar el servidor backend

```bash
cd backend
uvicorn main:app --reload
```

El servidor quedará disponible en: http://localhost:8000
Documentación interactiva: http://localhost:8000/docs

### 3. Abrir el frontend

Abre el archivo `frontend/index.html` directamente en tu navegador.

> En Windows puedes hacer doble clic en el archivo, o arrastrarlo al navegador.

---

## Uso del sistema

| Sección | Descripción |
|---------|-------------|
| **Dashboard** | Estadísticas generales y últimos/próximos mantenimientos |
| **Equipos** | CRUD completo de equipos industriales |
| **Tipos de Mantenimiento** | Gestión de tipos (preventivo, correctivo, predictivo, etc.) |
| **Mantenimientos** | Registro y búsqueda con filtros por equipo, tipo y fechas |
| **Historial** | Vista detallada del historial de un equipo específico |

---

## Endpoints principales de la API

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/stats` | Estadísticas generales |
| GET/POST | `/equipos/` | Listar / Crear equipos |
| GET/PUT/DELETE | `/equipos/{id}` | Obtener / Editar / Eliminar equipo |
| GET/POST | `/tipos-mantenimiento/` | Listar / Crear tipos |
| GET/PUT/DELETE | `/tipos-mantenimiento/{id}` | Obtener / Editar / Eliminar tipo |
| GET/POST | `/mantenimientos/` | Listar (con filtros) / Crear mantenimientos |
| GET/PUT/DELETE | `/mantenimientos/{id}` | Obtener / Editar / Eliminar mantenimiento |
| GET | `/mantenimientos/historial/{equipo_id}` | Historial de un equipo |

---

## Base de datos

Se genera automáticamente el archivo `backend/mantenimiento.db` (SQLite) la primera vez que se ejecuta el servidor.

---

## Notas de desarrollo

- El backend corre en el puerto `8000` y tiene CORS abierto para desarrollo.
- Para producción, cambiar `allow_origins=["*"]` por el dominio del frontend.
- La base de datos SQLite no requiere instalación adicional.
