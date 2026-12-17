from abc import ABC, abstractmethod
from Domain.Pago import Pago

class RegistrarCompraUseCase(ABC):
    @abstractmethod
    async def registrar(self, pago:Pago) -> bool:...

class ConsultarComprasUseCase(ABC):
    @abstractmethod
    async def consultar(self, usuario:str) -> list[Pago]: ...

