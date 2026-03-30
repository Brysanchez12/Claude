from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import date, timedelta

from database import engine, Base, get_db

# Importar todos los modelos para que SQLAlchemy registre las tablas
import models  # noqa: F401

from routes import equipos, tipos_mantenimiento, mantenimientos

# Crear las tablas en la base de datos si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Sistema de Mantenimiento Industrial",
    description="API REST para gestión de mantenimientos de equipos industriales",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS para permitir peticiones desde el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(equipos.router)
app.include_router(tipos_mantenimiento.router)
app.include_router(mantenimientos.router)


@app.get("/", tags=["Root"])
def root():
    return {
        "mensaje": "API del Sistema de Mantenimiento Industrial",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/stats", tags=["Estadísticas"])
def get_stats(db: Session = Depends(get_db)):
    from models.equipo import Equipo
    from models.mantenimiento import Mantenimiento

    hoy = date.today()
    proximos_30_dias = hoy + timedelta(days=30)

    total_equipos = db.query(Equipo).count()
    equipos_activos = db.query(Equipo).filter(Equipo.estado == "activo").count()
    total_mantenimientos = db.query(Mantenimiento).count()

    proximos = db.query(Mantenimiento).filter(
        Mantenimiento.proxima_fecha >= hoy,
        Mantenimiento.proxima_fecha <= proximos_30_dias
    ).count()

    # Mantenimientos del mes actual
    primer_dia_mes = hoy.replace(day=1)
    del_mes = db.query(Mantenimiento).filter(
        Mantenimiento.fecha >= primer_dia_mes,
        Mantenimiento.fecha <= hoy
    ).count()

    return {
        "total_equipos": total_equipos,
        "equipos_activos": equipos_activos,
        "equipos_inactivos": total_equipos - equipos_activos,
        "total_mantenimientos": total_mantenimientos,
        "mantenimientos_del_mes": del_mes,
        "proximos_mantenimientos_30_dias": proximos,
    }
