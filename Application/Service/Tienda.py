from abc import ABC

from sqlalchemy import true

from Domain.Tienda import Tienda
from Application.Port.In.Tienda import RegistrarTiendaUseCase, ActualizarTiendaUseCase
from Application.Port.Out.Tienda import TiendaRepository


class RegistrarTiendaService(RegistrarTiendaUseCase):
    def __init__(self, repository: TiendaRepository):
        self.repository = repository

    async def registrar(self, tienda: Tienda) -> bool:
        consulta = await self.repository.consultar(tienda.nombre)

        resultado: bool = False

        if consulta is None:
            resultado = await self.repository.guardar(tienda)

        return resultado

class ActualizarTiendaService(ActualizarTiendaUseCase):
    def __init__(self, repository: TiendaRepository):
        self.repository = repository

    async def actualizar(self, tienda: str) -> bool:
        consulta = await self.repository.consultar(tienda)

        resultado: bool = False

        if consulta is not None:
            resultado = await self.repository.actualizar(tienda)

        return resultado