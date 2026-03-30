from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models.tipo_mantenimiento import TipoMantenimiento
from schemas.tipo_mantenimiento import (
    TipoMantenimientoCreate,
    TipoMantenimientoUpdate,
    TipoMantenimientoResponse
)

router = APIRouter(prefix="/tipos-mantenimiento", tags=["Tipos de Mantenimiento"])


@router.get("/", response_model=List[TipoMantenimientoResponse])
def listar_tipos(db: Session = Depends(get_db)):
    return db.query(TipoMantenimiento).order_by(TipoMantenimiento.nombre).all()


@router.get("/{tipo_id}", response_model=TipoMantenimientoResponse)
def obtener_tipo(tipo_id: int, db: Session = Depends(get_db)):
    tipo = db.query(TipoMantenimiento).filter(TipoMantenimiento.id == tipo_id).first()
    if not tipo:
        raise HTTPException(status_code=404, detail="Tipo de mantenimiento no encontrado")
    return tipo


@router.post("/", response_model=TipoMantenimientoResponse, status_code=status.HTTP_201_CREATED)
def crear_tipo(tipo: TipoMantenimientoCreate, db: Session = Depends(get_db)):
    existente = db.query(TipoMantenimiento).filter(
        TipoMantenimiento.nombre.ilike(tipo.nombre)
    ).first()
    if existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe el tipo de mantenimiento '{tipo.nombre}'"
        )
    db_tipo = TipoMantenimiento(**tipo.model_dump())
    db.add(db_tipo)
    db.commit()
    db.refresh(db_tipo)
    return db_tipo


@router.put("/{tipo_id}", response_model=TipoMantenimientoResponse)
def actualizar_tipo(tipo_id: int, tipo: TipoMantenimientoUpdate, db: Session = Depends(get_db)):
    db_tipo = db.query(TipoMantenimiento).filter(TipoMantenimiento.id == tipo_id).first()
    if not db_tipo:
        raise HTTPException(status_code=404, detail="Tipo de mantenimiento no encontrado")

    datos = tipo.model_dump(exclude_unset=True)

    if "nombre" in datos and datos["nombre"].lower() != db_tipo.nombre.lower():
        existente = db.query(TipoMantenimiento).filter(
            TipoMantenimiento.nombre.ilike(datos["nombre"])
        ).first()
        if existente:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe el tipo de mantenimiento '{datos['nombre']}'"
            )

    for campo, valor in datos.items():
        setattr(db_tipo, campo, valor)

    db.commit()
    db.refresh(db_tipo)
    return db_tipo


@router.delete("/{tipo_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_tipo(tipo_id: int, db: Session = Depends(get_db)):
    db_tipo = db.query(TipoMantenimiento).filter(TipoMantenimiento.id == tipo_id).first()
    if not db_tipo:
        raise HTTPException(status_code=404, detail="Tipo de mantenimiento no encontrado")
    db.delete(db_tipo)
    db.commit()
