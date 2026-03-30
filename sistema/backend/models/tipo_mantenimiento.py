from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database import Base


class TipoMantenimiento(Base):
    __tablename__ = "tipos_mantenimiento"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False, unique=True)
    descripcion = Column(String(500), nullable=True)

    mantenimientos = relationship("Mantenimiento", back_populates="tipo_mantenimiento")
