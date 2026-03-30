from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
from models.equipo import Equipo
from schemas.equipo import EquipoCreate, EquipoUpdate, EquipoResponse

router = APIRouter(prefix="/equipos", tags=["Equipos"])


@router.get("/", response_model=List[EquipoResponse])
def listar_equipos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    estado: Optional[str] = Query(None),
    buscar: Optional[str] = Query(None, description="Buscar por nombre o código"),
    db: Session = Depends(get_db)
):
    query = db.query(Equipo)
    if estado:
        query = query.filter(Equipo.estado == estado)
    if buscar:
        term = f"%{buscar}%"
        query = query.filter(
            Equipo.nombre.ilike(term) | Equipo.codigo.ilike(term)
        )
    return query.order_by(Equipo.nombre).offset(skip).limit(limit).all()


@router.get("/{equipo_id}", response_model=EquipoResponse)
def obtener_equipo(equipo_id: int, db: Session = Depends(get_db)):
    equipo = db.query(Equipo).filter(Equipo.id == equipo_id).first()
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")
    return equipo


@router.post("/", response_model=EquipoResponse, status_code=status.HTTP_201_CREATED)
def crear_equipo(equipo: EquipoCreate, db: Session = Depends(get_db)):
    existente = db.query(Equipo).filter(Equipo.codigo == equipo.codigo).first()
    if existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe un equipo con el código '{equipo.codigo}'"
        )
    db_equipo = Equipo(**equipo.model_dump())
    db.add(db_equipo)
    db.commit()
    db.refresh(db_equipo)
    return db_equipo


@router.put("/{equipo_id}", response_model=EquipoResponse)
def actualizar_equipo(equipo_id: int, equipo: EquipoUpdate, db: Session = Depends(get_db)):
    db_equipo = db.query(Equipo).filter(Equipo.id == equipo_id).first()
    if not db_equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    datos = equipo.model_dump(exclude_unset=True)

    if "codigo" in datos and datos["codigo"] != db_equipo.codigo:
        existente = db.query(Equipo).filter(Equipo.codigo == datos["codigo"]).first()
        if existente:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe un equipo con el código '{datos['codigo']}'"
            )

    for campo, valor in datos.items():
        setattr(db_equipo, campo, valor)

    db.commit()
    db.refresh(db_equipo)
    return db_equipo


@router.delete("/{equipo_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_equipo(equipo_id: int, db: Session = Depends(get_db)):
    db_equipo = db.query(Equipo).filter(Equipo.id == equipo_id).first()
    if not db_equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")
    db.delete(db_equipo)
    db.commit()
