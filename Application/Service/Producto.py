from sqlalchemy.util import await_

from Domain.Producto import Producto
from Application.Port.In.Producto import *
from Application.Port.Out.Producto import *


class RegistrarProductoService(RegistrarProductoUseCase):
    def __init__(self, repository: ProductoRepository):
        self.repository = repository

    async def registrar(self, producto: Producto) -> bool:
        consulta = await self.repository.consultarPorNombreyTienda(producto.tienda.nombre,producto.nombre)

        resultado: bool = False

        if consulta is None:
            resultado = await self.repository.guardar(producto)

        return resultado

class SubirProductoService(SubirProductoUseCase):
    def __init__(self, repository: ProductoRepository):
        self.repository = repository

    async def subir(self, producto: Producto) -> bool:
        consulta = await self.repository.consultarPorNombreyTienda(producto.tienda.nombre, producto.nombre)

        resultado: bool = False

        if consulta is not None:
            resultado = await self.repository.actualizar(producto)

        return resultado

class BuscarProductosService(BuscarProductosUseCase):
    def __init__(self, repository: ProductoRepository):
        self.repository = repository

    async def buscar(self, producto: str, skip: int , limit: int) -> list[Producto]:
        resultado = []

        resultado.extend(await self.repository.consultarPorNombre(nombre=producto, skip=skip, limit= limit))

        return resultado

class BuscarProductoService(BuscarProductoUseCase):
    def __init__(self, repository: ProductoRepository):
        self.repository = repository

    async def buscar(self, producto: str, tienda:str) -> Producto|None:
        resultado = await self.repository.consultarPorNombreyTienda(nombre=producto, tienda=tienda)

        return resultado

class ActualizarImagenService(ActualizarImagenProductoUseCase):
    def __init__(self, repository: ProductoRepository):
        self.repository = repository

    async def actualizar(self, productoNombre:str, productoTienda:str) -> bool:
        resultado = False

        consulta = await self.repository.consultarPorNombreyTienda(productoTienda,productoNombre)

        if consulta is not None:
            resultado = await self.repository.actualizarImagen(productoNombre, productoTienda)

        return resultado
