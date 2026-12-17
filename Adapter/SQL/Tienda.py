from sqlalchemy.ext.asyncio import AsyncSession

from Application.Port.Out.Tienda import TiendaRepository
from Domain.Tienda import Tienda
from sqlalchemy import *
from Adapter.SQL.PostgrestManager import get_db
from Adapter.SQL.Tablas import *
from abc import ABC

class PostgrestTiendaRepository(TiendaRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def guardar(self, tienda: Tienda) -> bool:
        try:
            tiendadb = TiendaTabla(nombre=tienda.nombre, logo=tienda.logo, paypal=tienda.paypal)
            self.session.add(tiendadb)
            await self.session.commit()
            await self.session.refresh(tiendadb)

        except Exception as e:
            print(e)
            return False
        return True

    async def consultar(self, tienda: str) -> Tienda | None:
        try:
            query = select(TiendaTabla).where(TiendaTabla.nombre == tienda)
            resulttiendadb = await self.session.execute(query)
            tiendadb = resulttiendadb.scalar_one_or_none()
            if tiendadb:
                return Tienda(nombre = tiendadb.nombre, logo=tiendadb.logo, paypal=tiendadb.paypal)
        except Exception as e:
            print(e)

        return None

    async def actualizar(self, tienda: str) -> bool:
        try:
            query = select(TiendaTabla).where(TiendaTabla.nombre == tienda)
            resulttiendadb = await self.session.execute(query)
            tiendadb = resulttiendadb.scalar_one_or_none()
            tiendadb.logo = True
            await self.session.commit()
            await self.session.refresh(tiendadb)
        except Exception as e:
            print(e)
            return False
        return True
