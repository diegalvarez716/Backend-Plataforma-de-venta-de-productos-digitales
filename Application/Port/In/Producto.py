from abc import ABC, abstractmethod
from Domain.Producto import Producto
from typing import Optional

class RegistrarProductoUseCase(ABC):
    @abstractmethod
    async def registrar(self, producto:Producto) -> bool:...

class SubirProductoUseCase(ABC):
    @abstractmethod
    async def subir(self, producto:Producto) -> bool:...

class BuscarProductosUseCase(ABC):
    @abstractmethod
    async def buscar(self, producto:str,skip:int, limit:int) -> list[Producto]:...

class BuscarProductoUseCase(ABC):
    @abstractmethod
    async def buscar(self, producto:str, tienda:str) -> Producto|None:...

class ActualizarImagenProductoUseCase(ABC):
    @abstractmethod
    async def actualizar(self, productoNombre:str, productoTienda:str) -> bool:...




