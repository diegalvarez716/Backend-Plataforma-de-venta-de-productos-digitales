from sqlalchemy.ext.asyncio import AsyncSession

from Adapter.SQL.Producto import PostgrestProductoRepository
from Application.Port.Out.Valoracion import ValoracionRepository
from Domain.Tienda import Tienda
from Domain.Usuario import Usuario
from Domain.Valoracion import Valoracion
from Domain.Producto import Producto
from sqlalchemy import *
from Adapter.SQL.Tablas import *


class PostgrestValoracionRepository(ValoracionRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def guardar(self, valoracion: Valoracion) -> bool:
        try:
            valoraciondb = ValoracionTabla(valoracion=valoracion.valoracion, productoNombre=valoracion.producto.nombre,
                                           productoTienda=valoracion.producto.tienda.nombre, usuario= valoracion.usuario.email)
            self.session.add(valoraciondb)
            await self.session.commit()
            await self.session.refresh(valoraciondb)
        except Exception as e:
            print(e)
            return False
        return True

    async def consultar(self,productoNombre:str, productoTienda:str) -> list[Valoracion]:
        valoraciones=[]
        try:
            query = select(ValoracionTabla).where(ValoracionTabla.productoNombre == productoNombre,
                                                  ValoracionTabla.productoTienda == productoTienda)
            resultvaloraciondb = await self.session.execute(query)
            valoracionesdb = resultvaloraciondb.scalars()

            for valoraciondb in valoracionesdb:
                queryusuario = select(UsuarioTabla).where(UsuarioTabla.email == valoraciondb.usuario)
                resultusuariodb= await self.session.execute(queryusuario)
                usuariodb = resultusuariodb.scalar_one()
                usuario = Usuario(nombre = usuariodb.nombre, apellido = usuariodb.apellido, email=usuariodb.email, imagenperfil= usuariodb.imagenperfil)

                queryprodcuto = select(ProductoTabla).where(ProductoTabla.nombre == valoraciondb.productoNombre, ProductoTabla.tienda == valoraciondb.productoTienda)
                resultproductodb= await self.session.execute(queryprodcuto)
                productodb = resultproductodb.scalar_one()

                querytienda = select(TiendaTabla).where(TiendaTabla.nombre == productodb.tienda)
                resulttiendadb = await self.session.execute(querytienda)
                tiendadb = resulttiendadb.scalar_one()

                producto = Producto(
                    nombre=productodb.nombre, MIME=productodb.MIME, precio=productodb.precio,
                    disponible=productodb.disponible,
                    imagen=productodb.imagen,
                    tienda=Tienda(nombre=tiendadb.nombre, logo=tiendadb.logo, paypal=tiendadb.paypal)
                )
                valoraciones.append(
                    Valoracion(
                        valoracion=valoraciondb.valoracion, usuario=usuario, producto=producto
                    )
                )
        except Exception as e:
            print(e)
        return valoraciones

    async def existe(self, valoracion: Valoracion) -> bool:
        try:
            query = select(ValoracionTabla).where(ValoracionTabla.usuario == valoracion.usuario.email,
                                                  ValoracionTabla.productoNombre == valoracion.producto.nombre,
                                                  ValoracionTabla.productoTienda == valoracion.producto.tienda.nombre)

            resultvaloraciondb = await self.session.execute(query)
            valoraciondb = resultvaloraciondb.scalar_one_or_none()

            if not valoraciondb:
              return False
        except Exception as e:
            print(e)

        return True