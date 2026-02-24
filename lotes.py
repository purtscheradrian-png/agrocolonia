from sqlalchemy import Column, Integer, String, Float
from database import Base

class Lote(Base):
    __tablename__ = "lotes"

    id = Column(Integer, primary_key=True, index=True)
    numero_lote = Column(String, unique=True, index=True)
    especie = Column(String)
    variedad = Column(String)
    bultos = Column(Integer)
    kilos = Column(Float)
    fecha_produccion = Column(String)
    propietario = Column(String)
    comentarios = Column(String)