from pydantic import BaseModel, field_validator
from typing import Optional


class TipoMantenimientoBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None

    @field_validator("nombre")
    @classmethod
    def no_vacio(cls, v):
        if not v or not v.strip():
            raise ValueError("El nombre no puede estar vacío")
        return v.strip()


class TipoMantenimientoCreate(TipoMantenimientoBase):
    pass


class TipoMantenimientoUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None


class TipoMantenimientoResponse(BaseModel):
    id: int
    nombre: str
    descripcion: Optional[str] = None

    model_config = {"from_attributes": True}
