from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKeyConstraint, ForeignKey, Boolean

Base = declarative_base()
class PagoTabla(Base):
    __tablename__ = "Pago"
    codigo = Column(String, primary_key=True, unique=True, nullable=False)
    monto = Column(Float, nullable=False)
    fecha = Column(DateTime, nullable=False)
    productoNombre = Column(String, nullable=False, index=True)
    productoTienda = Column(String, nullable=False, index=True)
    pagador = Column(String, nullable=False, index=True)

    __table_args__ = (
        ForeignKeyConstraint(
            ["productoNombre", "productoTienda"],
            ["Producto.nombre", "Producto.tienda"],
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["pagador"],
            ["Usuario.email"],
            ondelete="CASCADE",
        ),
    )

class ProductoTabla(Base):
    __tablename__ = "Producto"
    nombre = Column(String, primary_key=True, nullable=False, index=True)
    tienda = Column(String, ForeignKey("Tienda.nombre"), primary_key=True,nullable=False, index=True)
    MIME = Column(String, nullable=False)
    precio = Column(Float, nullable=False)
    disponible = Column(Boolean, nullable=False)
    imagen = Column(Boolean, nullable=False)

class TiendaTabla(Base):
    __tablename__ = "Tienda"
    nombre = Column(String, primary_key=True, nullable=False, index=True)
    paypal = Column(String, nullable=False)
    logo = Column(Boolean, nullable=True)

class UsuarioTabla(Base):
    __tablename__ = "Usuario"
    nombre = Column(String, nullable=False)
    apellido = Column(String, nullable=False)
    email = Column(String,primary_key=True ,nullable=False)
    imagenperfil = Column(String, nullable=False)
    tienda = Column(String,ForeignKey("Tienda.nombre"),nullable=True)

class ValoracionTabla(Base):
    __tablename__ = "Valoracion"
    valoracion = Column(Integer, nullable=False)
    productoNombre = Column(String, primary_key=True,nullable=False,index=True)
    productoTienda = Column(String, primary_key=True,nullable=False, index=True)
    usuario = Column(String, primary_key=True,nullable=False)

    __table_args__ = (
        ForeignKeyConstraint(
            ["productoNombre", "productoTienda"],
            ["Producto.nombre", "Producto.tienda"],
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["usuario"],
            ["Usuario.email"],
            ondelete="CASCADE",
        ),
    )
