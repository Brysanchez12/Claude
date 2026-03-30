from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import date


class MantenimientoBase(BaseModel):
    equipo_id: int
    tipo_mantenimiento_id: int
    fecha: date
    tecnico_responsable: str
    descripcion_trabajo: Optional[str] = None
    observaciones: Optional[str] = None
    costo: Optional[float] = 0.0
    proxima_fecha: Optional[date] = None

    @field_validator("tecnico_responsable")
    @classmethod
    def no_vacio(cls, v):
        if not v or not v.strip():
            raise ValueError("El técnico responsable no puede estar vacío")
        return v.strip()

    @field_validator("costo")
    @classmethod
    def costo_positivo(cls, v):
        if v is not None and v < 0:
            raise ValueError("El costo no puede ser negativo")
        return v


class MantenimientoCreate(MantenimientoBase):
    pass


class MantenimientoUpdate(BaseModel):
    equipo_id: Optional[int] = None
    tipo_mantenimiento_id: Optional[int] = None
    fecha: Optional[date] = None
    tecnico_responsable: Optional[str] = None
    descripcion_trabajo: Optional[str] = None
    observaciones: Optional[str] = None
    costo: Optional[float] = None
    proxima_fecha: Optional[date] = None


class MantenimientoResponse(BaseModel):
    id: int
    equipo_id: int
    tipo_mantenimiento_id: int
    fecha: date
    tecnico_responsable: str
    descripcion_trabajo: Optional[str] = None
    observaciones: Optional[str] = None
    costo: Optional[float] = 0.0
    proxima_fecha: Optional[date] = None
    equipo_nombre: Optional[str] = None
    equipo_codigo: Optional[str] = None
    tipo_nombre: Optional[str] = None

    model_config = {"from_attributes": True}
