from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime


ESTADOS_VALIDOS = {"activo", "inactivo", "en_mantenimiento"}


class EquipoBase(BaseModel):
    nombre: str
    codigo: str
    descripcion: Optional[str] = None
    ubicacion: Optional[str] = None
    estado: Optional[str] = "activo"

    @field_validator("estado")
    @classmethod
    def validar_estado(cls, v):
        if v and v not in ESTADOS_VALIDOS:
            raise ValueError(f"Estado debe ser uno de: {', '.join(ESTADOS_VALIDOS)}")
        return v

    @field_validator("nombre", "codigo")
    @classmethod
    def no_vacio(cls, v):
        if not v or not v.strip():
            raise ValueError("El campo no puede estar vacío")
        return v.strip()


class EquipoCreate(EquipoBase):
    pass


class EquipoUpdate(BaseModel):
    nombre: Optional[str] = None
    codigo: Optional[str] = None
    descripcion: Optional[str] = None
    ubicacion: Optional[str] = None
    estado: Optional[str] = None

    @field_validator("estado")
    @classmethod
    def validar_estado(cls, v):
        if v and v not in ESTADOS_VALIDOS:
            raise ValueError(f"Estado debe ser uno de: {', '.join(ESTADOS_VALIDOS)}")
        return v


class EquipoResponse(BaseModel):
    id: int
    nombre: str
    codigo: str
    descripcion: Optional[str] = None
    ubicacion: Optional[str] = None
    estado: str
    fecha_registro: Optional[datetime] = None

    model_config = {"from_attributes": True}
