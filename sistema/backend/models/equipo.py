from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from database import Base
import datetime


class Equipo(Base):
    __tablename__ = "equipos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    codigo = Column(String(50), unique=True, nullable=False, index=True)
    descripcion = Column(String(500), nullable=True)
    ubicacion = Column(String(200), nullable=True)
    fecha_registro = Column(DateTime, default=datetime.datetime.utcnow)
    estado = Column(String(20), default="activo", nullable=False)

    mantenimientos = relationship(
        "Mantenimiento",
        back_populates="equipo",
        cascade="all, delete-orphan"
    )
