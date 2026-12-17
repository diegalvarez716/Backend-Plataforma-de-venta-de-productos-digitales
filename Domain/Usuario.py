
from dataclasses import dataclass, field
from typing import Optional
from Domain.Tienda import Tienda


@dataclass
class Usuario:
    nombre: str
    apellido: str
    email: str
    imagenperfil: str

    tienda: Optional[Tienda] = field(
        default=None, repr=False
    )
