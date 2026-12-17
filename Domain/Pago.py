from dataclasses import dataclass, field
from datetime import datetime

from Domain.Usuario import Usuario
from Domain.Producto import Producto


@dataclass
class Pago:
    codigo:str
    monto:float
    fecha:datetime
    pagador:Usuario
    producto:Producto
