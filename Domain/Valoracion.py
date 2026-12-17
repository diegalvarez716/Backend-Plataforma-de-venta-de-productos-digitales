
from dataclasses import dataclass, field
from Domain.Usuario import Usuario
from Domain.Producto import Producto

@dataclass
class Valoracion:
    valoracion: int
    usuario: Usuario
    producto: Producto
