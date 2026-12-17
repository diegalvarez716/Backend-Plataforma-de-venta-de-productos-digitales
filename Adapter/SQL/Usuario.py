from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from Application.Port.Out.Usuario import UsuarioRepository
from Domain.Usuario import Usuario
from sqlalchemy import *
from Adapter.SQL.PostgrestManager import get_db
from Adapter.SQL.Tablas import *
from abc import ABC

class PostgrestUsuarioRepository(UsuarioRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def guardar(self, usuario: Usuario) -> bool:
        try:
            usuariodb = UsuarioTabla(nombre=usuario.nombre, apellido=usuario.apellido, email=usuario.email, imagenperfil=usuario.imagenperfil)
            self.session.add(usuariodb)
            await self.session.commit()
            await self.session.refresh(usuariodb)
        except Exception as e:
            print(e)
            return False
        return True

    async def consultar(self, email: str) -> Usuario | None:
        try:
            query = select(UsuarioTabla).where(UsuarioTabla.email == email)
            result = await self.session.execute(query)
            usuariodb = result.scalar_one_or_none()
            print("Usuario conseguido en la base de datos" + f"{usuariodb.nombre} {usuariodb.apellido} {usuariodb.email} {usuariodb.imagenperfil}")
            if usuariodb:
                return Usuario(usuariodb.nombre, usuariodb.apellido, usuariodb.email,usuariodb.imagenperfil)
        except Exception as e:
            print(e)
            return None

        return None
