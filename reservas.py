from sqlalchemy import Column, Integer, String, Float, ForeignKey
from database import Base

class Reserva(Base):
    __tablename__ = "reservas"

    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"))
    especie = Column(String)
    variedad = Column(String)
    kilos_estimados = Column(Float)

    kilos_entregados = Column(Float, default=0)
    estado = Column(String, default="ACTIVA")

    fecha_reserva = Column(String)
    comentarios = Column(String)