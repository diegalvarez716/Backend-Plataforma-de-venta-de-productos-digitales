import dataclasses
from datetime import datetime
from fastapi import HTTPException, APIRouter, Body, Depends
from fastapi.responses import RedirectResponse
from starlette import status
from authlib.integrations.starlette_client import OAuth
from typing import Annotated
from starlette.requests import Request
from Adapter.API.Dependencies.Token import decodificarJWT
from Adapter.API.Schemas.Schemas import PagoSchema
from Adapter.API.Schemas.Schemas import ProductoSchema
from Adapter.SQL.Producto import PostgrestProductoRepository
from Application.Service.Pago import *
from Adapter.SQL.Pago import PosgrestPagoRepository
from Adapter.SQL.Usuario import PostgrestUsuarioRepository
from Adapter.API.Dependencies.Paypal import crear_orden_paypal, capturar_orden_paypal
from Adapter.SQL.PostgrestManager import get_db
from Application.Service.Producto import BuscarProductoService
from Domain.Tienda import Tienda

router = APIRouter(prefix="/pago", dependencies=[Depends(decodificarJWT)])

@router.post("/")
async def crear_orden(producto:Annotated[str,Body(embed=True)], tienda: Annotated[str,Body(embed=True)], session = Depends(get_db)):
    """
        1. Recibe el monto y crea la orden en PayPal.
        2. Retorna el order_id y los enlaces de redirección (approval_url) al frontend.
        """
    repository = PostgrestProductoRepository(session)
    servicio = BuscarProductoService(repository)
    consulta = await servicio.buscar(producto=producto, tienda=tienda)
    if not(consulta):
        raise HTTPException(status_code=400, detail="Producto no existe")

    orden_paypal = await crear_orden_paypal(consulta.precio)

    # Extraer el enlace de aprobación (donde el usuario debe autorizar el pago)
    approval_url = next(
        (link["href"] for link in orden_paypal.get("links", []) if link["rel"] == "approve"),
        None
    )

    return {
        "order_id": orden_paypal["id"],
        "status": orden_paypal["status"],
        "approval_url": approval_url
    }

@router.post("/caputra")
async def capturar_orden(request: Request,
                         productoNombre:Annotated[str,Body(embed=True)],
                         productoTienda:Annotated[str,Body(embed=True)],
                         ordenid:Annotated[str,Body(embed=True)],
                         session = Depends(get_db)):

    resultado = await capturar_orden_paypal(ordenid)

    # Verificar si el pago fue completado exitosamente
    if resultado.get("status") == "COMPLETED":
        try:
            usuariorepository = PostgrestUsuarioRepository(session)
            comprador = await usuariorepository.consultar(request.state.email)

            if not comprador:
                raise HTTPException(status_code=500, detail="Problemas al consultar el usuario comorador")

            prodcutorepository = PostgrestProductoRepository(session)
            productoservicio = BuscarProductoService(prodcutorepository)

            producto = await  productoservicio.buscar(productoNombre, productoTienda)

            if not producto:
                raise HTTPException(status_code=400, detail="Producto no existe")

            pagorepository = PosgrestPagoRepository(session)
            pagoservicio = RegistrarCompraService(pagorepository)


            pago = Pago(
                codigo=resultado["purchase_units"][0]["payments"]["captures"][0]["id"],
                monto=producto.precio, fecha=datetime.now(), pagador=comprador,
                producto=Producto(
                    nombre=producto.nombre,MIME=producto.MIME,precio=producto.precio,disponible=producto.disponible,imagen=producto.imagen,
                    tienda=Tienda(
                        nombre=producto.tienda.nombre, logo=producto.tienda.logo,paypal=producto.tienda.paypal
                    )
                )
            )

            registrado = await pagoservicio.registrar(pago)

            if not registrado:
                raise HTTPException(status_code=500, detail="Problemas al registrar el pago")

            return {
                "status": "success",
                "transaction_id": resultado["purchase_units"][0]["payments"]["captures"][0]["id"],
                "details": resultado
            }
        except Exception as e:
            print(e)
    raise HTTPException(status_code=500, detail="El pago no pudo ser completado")

@router.get("/")
async def consultar_compras(request: Request, session = Depends(get_db)):
    try:
        repository = PosgrestPagoRepository(session)
        servicio = ConsultarComprasService(repository)
        resultado = await servicio.consultar(request.state.email)

        return {"pagos": resultado}
    except Exception as e:
        print(e)

    raise HTTPException(status_code=500, detail="Problemas al consultar compras")