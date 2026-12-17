from abc import ABC, abstractmethod
from Domain.Valoracion import Valoracion
from Domain.Producto import Producto

class SubirValoracionUseCase(ABC):
    @abstractmethod
    async def subir(self, valoracion:Valoracion) -> bool:...


class ConsultarValoracionesUseCase(ABC):
    @abstractmethod
    async def consultar(self, productoNombre:str, productoTienda:str) -> list[Valoracion]:...
