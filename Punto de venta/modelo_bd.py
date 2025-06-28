from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Pedido(Base):
    """Modelo de la base de datos para pedidos y presupuestos."""
    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre_cliente = Column(String(100), nullable=False)
    telefono_cliente = Column(String(20), nullable=False)
    producto = Column(String(255), nullable=False)
    cantidad = Column(Integer, nullable=False)
    requisitos = Column(String(255), nullable=True)
    confirmado = Column(Boolean, default=False)  # Indica si el pedido ha sido confirmado

class Producto(Base):
    """Modelo de la base de datos para el catálogo de productos."""
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    codigo = Column(String(50), unique=True, nullable=False)
    nombre = Column(String(100), nullable=False)
    precio = Column(Float, nullable=False)

class Venta(Base):
    """Modelo de la base de datos para registrar ventas."""
    __tablename__ = "ventas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fecha_hora = Column(DateTime, nullable=False)
    productos = Column(String(255), nullable=False)
    precio_sin_interes = Column(Float, nullable=False)
    precio_con_interes = Column(Float, nullable=False)
    metodo_pago = Column(String(5), nullable=False)
    nombre_cliente = Column(String(100), nullable=False)

