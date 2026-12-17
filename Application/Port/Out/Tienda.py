from abc import ABC, abstractmethod
from Domain.Tienda import Tienda

class TiendaRepository(ABC):
    @abstractmethod
    async def guardar(self, tienda:Tienda)-> bool:...

    @abstractmethod
    async def consultar(self, tienda:str) -> Tienda|None:...

    @abstractmethod
    async def actualizar(self, tienda:str)->bool:...