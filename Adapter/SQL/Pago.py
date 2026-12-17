from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from Application.Port.Out.Pago import PagoRepository
from Domain.Pago import Pago
from sqlalchemy import *
from Adapter.SQL.PostgrestManager import get_db
from Adapter.SQL.Tablas import *
from abc import ABC

from Domain.Producto import Producto
from Domain.Tienda import Tienda
from Domain.Usuario import Usuario


class PosgrestPagoRepository(PagoRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def guardar(self, pago: Pago) -> bool:
        try:
            pagodb = PagoTabla(codigo=pago.codigo, monto=pago.monto, fecha=pago.fecha,
                                  productoNombre=pago.producto.nombre,
                                  productoTienda=pago.producto.tienda.nombre, pagador=pago.pagador.email)
            self.session.add(pagodb)
            await self.session.commit()
            await self.session.refresh(pagodb)
            return True
        except Exception as e:
            print(e)

        return False

    async def consultarPorCodigo(self, codigo: str) -> bool:
        try:
            query = select(PagoTabla).where(PagoTabla.codigo == codigo)
            result = await self.session.execute(query)
            pagodb = result.scalar_one_or_none()
            if pagodb:
                return True
        except Exception as e:
            print(e)

        return False

    async def consultarPorUsuario(self, usuario: str) -> list[Pago]:
        pagos: list[Pago] = []
        try:
            query = select(PagoTabla).where(PagoTabla.pagador == usuario)
            resultpagosdb = await self.session.execute(query)
            pagosdb = resultpagosdb.scalars()

            queryusuario = select(UsuarioTabla).where(UsuarioTabla.email == usuario)
            resultusuariodb = await self.session.execute(queryusuario)
            usuariodb = resultusuariodb.scalar_one()
            pagador: Usuario = Usuario(
                nombre=usuariodb.nombre, apellido=usuariodb.apellido, email=usuariodb.email, imagenperfil=usuariodb.imagenperfil
            )

            for pago in pagosdb:
                queryproducto = select(ProductoTabla).where(ProductoTabla.nombre == pago.productoNombre, ProductoTabla.tienda == pago.productoTienda)
                resultproductodb = await self.session.execute(queryproducto)
                productodb = resultproductodb.scalar_one()

                querytienda = select(TiendaTabla).where(TiendaTabla.nombre == productodb.tienda)
                resulttiendadb = await self.session.execute(querytienda)
                tiendadb = resulttiendadb.scalar_one()

                tienda:Tienda = Tienda(
                    nombre=tiendadb.nombre, logo=tiendadb.logo, paypal=tiendadb.paypal
                )

                producto:Producto = Producto(
                    nombre=productodb.nombre, MIME=productodb.MIME , precio=productodb.precio, disponible=productodb.disponible,
                    imagen=productodb.imagen, tienda=tienda
                )
                pagos.append(
                    Pago(
                        codigo=pago.codigo,monto=pago.monto, fecha=pago.fecha, pagador=pagador, producto=producto
                    )
                )


        except Exception as e:
            print(e)
        return pagos

    async def consultarPorUsuarioyProducto(self, usuario: str, producto: Producto) -> bool:
        try:
            query = select(PagoTabla).where(PagoTabla.pagador == usuario, PagoTabla.productoNombre == producto.nombre,
                                            PagoTabla.productoTienda == producto.tienda.nombre)

            resultpagodb = await self.session.execute(query)
            pagodb = resultpagodb.scalar_one_or_none()
            if pagodb:
                return True
        except Exception as e:
            print(e)
        return False