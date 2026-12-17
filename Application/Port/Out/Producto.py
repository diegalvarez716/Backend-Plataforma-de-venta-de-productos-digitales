from Domain.Producto import Producto
from abc import ABC, abstractmethod

class ProductoRepository(ABC):
    @abstractmethod
    async def guardar(self, producto:Producto) -> bool:...

    @abstractmethod
    async def actualizar(self, producto:Producto) -> bool:...

    @abstractmethod
    async def consultarPorNombre(self, nombre:str, skip:int, limit:int) -> list[Producto]:...

    @abstractmethod
    async def consultarPorNombreyTienda(self, tienda:str, nombre:str) -> Producto | None:...

    @abstractmethod
    async def actualizarImagen(self, productoNombre:str, productoTienda:str) -> bool:...

