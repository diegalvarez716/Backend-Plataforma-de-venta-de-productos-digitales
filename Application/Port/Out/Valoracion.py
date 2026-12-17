from abc import ABC, abstractmethod
from Domain.Producto import Producto
from Domain.Valoracion import Valoracion
from Domain.Usuario import Usuario

class ValoracionRepository(ABC):
    @abstractmethod
    async def guardar(self, valoracion: Valoracion)->bool:...

    @abstractmethod
    async def consultar(self, productoNombre:str, productoTienda:str)->list[Valoracion]:...

    @abstractmethod
    async def existe(self,valoracion: Valoracion)->bool:...