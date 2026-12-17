from abc import ABC, abstractmethod
from Domain.Tienda import Tienda

class RegistrarTiendaUseCase(ABC):
    @abstractmethod
    async def registrar(self, tienda: Tienda) -> bool: ...

class ActualizarTiendaUseCase(ABC):

    @abstractmethod
    async def actualizar(self, tienda: str) -> bool: ...