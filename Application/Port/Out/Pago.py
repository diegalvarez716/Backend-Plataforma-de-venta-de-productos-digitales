from abc import ABC, abstractmethod
from Domain.Pago import Pago
from Domain.Producto import Producto


class PagoRepository(ABC):
    @abstractmethod
    async def guardar(self, pago: Pago)-> bool:...

    @abstractmethod
    async def consultarPorCodigo(self, codigo: str)->bool:...

    @abstractmethod
    async def consultarPorUsuario(self, usuario:str)-> list[Pago]:...

    @abstractmethod
    async def consultarPorUsuarioyProducto(self, usuario:str, producto:Producto)-> bool:...



