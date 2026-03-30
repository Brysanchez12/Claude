# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the project

**Backend** (must be run from the `backend/` directory):
```bash
cd backend
python -m uvicorn main:app --reload --port 8000
```

**Frontend**: open `frontend/index.html` directly in a browser (no build step).

**Install dependencies**:
```bash
cd backend
pip install -r requirements.txt
```

## Architecture

Full-stack industrial equipment maintenance tracker. Strict separation between backend (REST API) and frontend (static files that consume the API).

### Backend — `backend/`

FastAPI + SQLAlchemy + SQLite. Three domain entities with one-to-many relationships:

```
Equipo (1) ──< Mantenimiento (N) >── (1) TipoMantenimiento
```

- `database.py` — SQLAlchemy engine, `SessionLocal`, `Base`, and `get_db` dependency
- `models/` — ORM classes; `models/__init__.py` imports all three so `Base.metadata.create_all()` in `main.py` picks them up
- `schemas/` — Pydantic request/response models; `MantenimientoResponse` includes joined fields (`equipo_nombre`, `equipo_codigo`, `tipo_nombre`) populated manually in the route layer
- `routes/mantenimientos.py` — uses `joinedload` on both relationships and a `_build_response()` helper to construct enriched responses; supports query filters `equipo_id`, `tipo_id`, `fecha_desde`, `fecha_hasta`
- `main.py` — registers routers, creates tables on startup, exposes `/stats` endpoint with aggregate counts

The SQLite file `mantenimiento.db` is auto-created in `backend/` on first run.

### Frontend — `frontend/`

Vanilla JS SPA with no build toolchain. Module pattern (`const XModule = (function(){...})()`):

- `js/api.js` — single `Api` object with all fetch calls; all modules use this exclusively
- `js/app.js` — `App` global: navigation (`App.navigate()`), shared modal (`App.modal.open/close/save`), confirm dialog (`App.confirm()`), toasts (`App.toast.success/error/warning/info`), dashboard data loading
- `js/equipos.js`, `js/tipos.js`, `js/mantenimientos.js`, `js/historial.js` — one module per domain, each exposes `init()` and `cargar()` called by `app.js` on section change

Script load order in `index.html` matters: `api.js` → domain modules → `app.js`.

When navigating to **Mantenimientos** or **Historial**, `app.js` preloads `EquiposModule` and `TiposModule` first to populate their select dropdowns.
