from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import date

from database import get_db
from models.mantenimiento import Mantenimiento
from models.equipo import Equipo
from models.tipo_mantenimiento import TipoMantenimiento
from schemas.mantenimiento import (
    MantenimientoCreate,
    MantenimientoUpdate,
    MantenimientoResponse
)

router = APIRouter(prefix="/mantenimientos", tags=["Mantenimientos"])


def _build_response(m: Mantenimiento) -> MantenimientoResponse:
    return MantenimientoResponse(
        id=m.id,
        equipo_id=m.equipo_id,
        tipo_mantenimiento_id=m.tipo_mantenimiento_id,
        fecha=m.fecha,
        tecnico_responsable=m.tecnico_responsable,
        descripcion_trabajo=m.descripcion_trabajo,
        observaciones=m.observaciones,
        costo=m.costo if m.costo is not None else 0.0,
        proxima_fecha=m.proxima_fecha,
        equipo_nombre=m.equipo.nombre if m.equipo else None,
        equipo_codigo=m.equipo.codigo if m.equipo else None,
        tipo_nombre=m.tipo_mantenimiento.nombre if m.tipo_mantenimiento else None,
    )


def _get_with_relations(db: Session):
    return db.query(Mantenimiento).options(
        joinedload(Mantenimiento.equipo),
        joinedload(Mantenimiento.tipo_mantenimiento)
    )


@router.get("/", response_model=List[MantenimientoResponse])
def listar_mantenimientos(
    equipo_id: Optional[int] = Query(None, description="Filtrar por equipo"),
    tipo_id: Optional[int] = Query(None, description="Filtrar por tipo de mantenimiento"),
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    query = _get_with_relations(db)

    if equipo_id:
        query = query.filter(Mantenimiento.equipo_id == equipo_id)
    if tipo_id:
        query = query.filter(Mantenimiento.tipo_mantenimiento_id == tipo_id)
    if fecha_desde:
        query = query.filter(Mantenimiento.fecha >= fecha_desde)
    if fecha_hasta:
        query = query.filter(Mantenimiento.fecha <= fecha_hasta)

    mantenimientos = query.order_by(Mantenimiento.fecha.desc()).offset(skip).limit(limit).all()
    return [_build_response(m) for m in mantenimientos]


@router.get("/historial/{equipo_id}", response_model=List[MantenimientoResponse])
def historial_equipo(equipo_id: int, db: Session = Depends(get_db)):
    equipo = db.query(Equipo).filter(Equipo.id == equipo_id).first()
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    mantenimientos = _get_with_relations(db).filter(
        Mantenimiento.equipo_id == equipo_id
    ).order_by(Mantenimiento.fecha.desc()).all()

    return [_build_response(m) for m in mantenimientos]


@router.get("/{mantenimiento_id}", response_model=MantenimientoResponse)
def obtener_mantenimiento(mantenimiento_id: int, db: Session = Depends(get_db)):
    m = _get_with_relations(db).filter(Mantenimiento.id == mantenimiento_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
    return _build_response(m)


@router.post("/", response_model=MantenimientoResponse, status_code=status.HTTP_201_CREATED)
def crear_mantenimiento(mantenimiento: MantenimientoCreate, db: Session = Depends(get_db)):
    equipo = db.query(Equipo).filter(Equipo.id == mantenimiento.equipo_id).first()
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    tipo = db.query(TipoMantenimiento).filter(
        TipoMantenimiento.id == mantenimiento.tipo_mantenimiento_id
    ).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de mantenimiento no encontrado")

    db_mant = Mantenimiento(**mantenimiento.model_dump())
    db.add(db_mant)
    db.commit()
    db.refresh(db_mant)

    return _build_response(
        _get_with_relations(db).filter(Mantenimiento.id == db_mant.id).first()
    )


@router.put("/{mantenimiento_id}", response_model=MantenimientoResponse)
def actualizar_mantenimiento(
    mantenimiento_id: int,
    mantenimiento: MantenimientoUpdate,
    db: Session = Depends(get_db)
):
    db_mant = db.query(Mantenimiento).filter(Mantenimiento.id == mantenimiento_id).first()
    if not db_mant:
        raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")

    datos = mantenimiento.model_dump(exclude_unset=True)

    if "equipo_id" in datos:
        equipo = db.query(Equipo).filter(Equipo.id == datos["equipo_id"]).first()
        if not equipo:
            raise HTTPException(status_code=404, detail="Equipo no encontrado")

    if "tipo_mantenimiento_id" in datos:
        tipo = db.query(TipoMantenimiento).filter(
            TipoMantenimiento.id == datos["tipo_mantenimiento_id"]
        ).first()
        if not tipo:
            raise HTTPException(status_code=404, detail="Tipo de mantenimiento no encontrado")

    for campo, valor in datos.items():
        setattr(db_mant, campo, valor)

    db.commit()
    db.refresh(db_mant)

    return _build_response(
        _get_with_relations(db).filter(Mantenimiento.id == db_mant.id).first()
    )


@router.delete("/{mantenimiento_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_mantenimiento(mantenimiento_id: int, db: Session = Depends(get_db)):
    db_mant = db.query(Mantenimiento).filter(Mantenimiento.id == mantenimiento_id).first()
    if not db_mant:
        raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
    db.delete(db_mant)
    db.commit()
