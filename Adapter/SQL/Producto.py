from sqlalchemy.ext.asyncio import AsyncSession
from Application.Port.Out.Producto import ProductoRepository
from Domain.Producto import Producto
from sqlalchemy import *
from Adapter.SQL.Tablas import *
from Domain.Tienda import Tienda


class PostgrestProductoRepository(ProductoRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def guardar(self, producto: Producto) -> bool:
        try:
            productodb = ProductoTabla(precio=producto.precio, nombre=producto.nombre,
                                       tienda=producto.tienda.nombre, MIME=producto.MIME, disponible = producto.disponible, imagen=producto.imagen)
            self.session.add(productodb)
            await self.session.commit()
            await self.session.refresh(productodb)
        except Exception as e:
            print(e)
            return False
        return True

    async def actualizar(self, producto: Producto) -> bool:
        try:
            query = select(ProductoTabla).where(ProductoTabla.nombre == producto.nombre,
                                                ProductoTabla.tienda == producto.tienda.nombre,)
            resultproductodb = await self.session.execute(query)
            productodb = resultproductodb.scalar_one()

            productodb.disponible = True

            await self.session.commit()
            await self.session.refresh(productodb)
        except Exception as e:
            print(e)
            return False
        return True

    async def consultarPorNombre(self, nombre: str, skip:int, limit:int) -> list[Producto]:
        resultado = []
        try:
            query = (
                select(ProductoTabla)
                .join(
                    ValoracionTabla,
                    (ProductoTabla.nombre == ValoracionTabla.productoNombre)
                    & (
                            ProductoTabla.tienda == ValoracionTabla.productoTienda
                    ),  # Cruce por la clave compuesta
                    isouter=True,  # True para incluir productos que aún no tengan valoraciones (Left Join)
                )
                .where(ProductoTabla.nombre.like('%'+nombre+'%'))
                .group_by(
                    ProductoTabla
                )  # Agrupamos por la entidad Producto (usa su clave compuesta)
                .order_by(
                    desc(func.coalesce(func.avg(ValoracionTabla.valoracion), 0))
                )# Ordena de mayor a menor promedio (si no tiene, cuenta como 0)
                .offset(skip).limit(limit)
            )

            resultprodcutosdb= await self.session.execute(query)
            productosdb = resultprodcutosdb.scalars()

            for productodb in productosdb:

                query = select(TiendaTabla).where(TiendaTabla.nombre == productodb.tienda)
                resulttiendadb= await self.session.execute(query)
                tiendadb = resulttiendadb.scalar_one()
                resultado.append(
                    Producto(
                        nombre = productodb.nombre, MIME=productodb.MIME, precio=productodb.precio, disponible=productodb.disponible,
                        imagen=productodb.imagen, tienda=Tienda(nombre=tiendadb.nombre, logo=tiendadb.logo, paypal=tiendadb.paypal)
                    )
                )

        except Exception as e:
            print(e)

        return resultado

    async def consultarPorNombreyTienda(self, tienda: str, nombre: str) -> Producto | None:
        try:
            query = select(ProductoTabla).where(ProductoTabla.nombre == nombre, ProductoTabla.tienda == tienda)
            resultproductodb= await self.session.execute(query)
            productodb = resultproductodb.scalar_one_or_none()

            if productodb:
                query = select(TiendaTabla).where(TiendaTabla.nombre == productodb.tienda)
                resulttienda = await self.session.execute(query)
                tiendadb = resulttienda.scalar_one()
                return Producto(
                    nombre=productodb.nombre, MIME=productodb.MIME, precio=productodb.precio,
                    disponible=productodb.disponible,
                    imagen=productodb.imagen,
                    tienda=Tienda(nombre=tiendadb.nombre, logo=tiendadb.logo, paypal=tiendadb.paypal)
                    )
        except Exception as e:
            print(e)
        return None

    async def actualizarImagen(self, productoNombre:str, productoTienda:str) -> bool:
        try:
            query = select(ProductoTabla).where(ProductoTabla.nombre == productoNombre,
                                                ProductoTabla.tienda == productoTienda,)
            resultproductodb = await self.session.execute(query)
            productodb = resultproductodb.scalar_one()
            productodb.imagen = True
            await self.session.commit()
            await self.session.refresh(productodb)
        except Exception as e:
            print(e)
            return False
        return True


