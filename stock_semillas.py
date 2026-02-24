from sqlalchemy import Column, Integer, String, Float, Date, DateTime
from sqlalchemy.sql import func
from database import Base


class StockSemilla(Base):
    __tablename__ = "stock_semillas"

    id = Column(Integer, primary_key=True, index=True)

    especie = Column(String, nullable=False)
    variedad = Column(String, nullable=False)

    numero_lote = Column(String, nullable=False, index=True)
    bultos = Column(Integer, nullable=False)
    kilos = Column(Float, nullable=False)

    fecha_produccion = Column(Date, nullable=False)
    propietario = Column(String, nullable=False)
    comentarios = Column(String, nullable=True)

    fecha_registro = Column(DateTime(timezone=True), server_default=func.now())