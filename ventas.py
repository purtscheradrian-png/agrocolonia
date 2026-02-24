from sqlalchemy import Column, Integer, String, Float, ForeignKey
from database import Base

class Venta(Base):
    __tablename__ = "ventas"

    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"))
    lote_id = Column(Integer, ForeignKey("lotes.id"))
    kilos = Column(Float)
    fecha = Column(String)
    comentarios = Column(String)