from Domain.Valoracion import Valoracion
from Domain.Producto import Producto
from Application.Port.In.Valoracion import *
from Application.Port.Out.Valoracion import *
from Application.Port.Out.Pago import *
from abc import ABC


class SubirValoracionService(SubirValoracionUseCase):

    def __init__(self, repositoryvaloracion: ValoracionRepository, repositorypago: PagoRepository):
        self.repositoryvaloracion = repositoryvaloracion
        self.repositorypago = repositorypago

    async def subir(self, valoracion: Valoracion) -> bool:
        existe = await self.repositoryvaloracion.existe(valoracion)
        comprado = await self.repositorypago.consultarPorUsuarioyProducto(valoracion.usuario.email, valoracion.producto)

        resultado:bool = False
        if not existe and comprado:
            resultado = await self.repositoryvaloracion.guardar(valoracion)

        return resultado

class ConsultarValoracionService(ConsultarValoracionesUseCase):
    def __init__(self, repository: ValoracionRepository):
        self.repository = repository

    async def consultar(self, productoNombre:str, productoTienda:str) -> list[Valoracion]:
        consulta = await self.repository.consultar(productoNombre, productoTienda)

        return consulta