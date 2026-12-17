
from dataclasses import dataclass, field
from Domain.Tienda import Tienda


@dataclass
class Producto:
    nombre: str
    MIME: str
    precio: float
    disponible: bool
    imagen: bool

    tienda: Tienda = field(
         repr=False
    )
