from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date
from sqlalchemy.orm import relationship
from database import Base


class Mantenimiento(Base):
    __tablename__ = "mantenimientos"

    id = Column(Integer, primary_key=True, index=True)
    equipo_id = Column(Integer, ForeignKey("equipos.id", ondelete="CASCADE"), nullable=False)
    tipo_mantenimiento_id = Column(Integer, ForeignKey("tipos_mantenimiento.id"), nullable=False)
    fecha = Column(Date, nullable=False)
    tecnico_responsable = Column(String(200), nullable=False)
    descripcion_trabajo = Column(String(1000), nullable=True)
    observaciones = Column(String(1000), nullable=True)
    costo = Column(Float, default=0.0, nullable=True)
    proxima_fecha = Column(Date, nullable=True)

    equipo = relationship("Equipo", back_populates="mantenimientos")
    tipo_mantenimiento = relationship("TipoMantenimiento", back_populates="mantenimientos")
