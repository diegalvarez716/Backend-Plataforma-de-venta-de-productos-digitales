import dataclasses
from fastapi import HTTPException, APIRouter, Body, Depends
from typing import Annotated
from Adapter.API.Dependencies.Token import decodificarJWT
from Adapter.API.Schemas.Schemas import ValoracionSchema
from Adapter.API.Schemas.Schemas import ProductoSchema
from Application.Service.Valoracion import *
from Domain.Producto import Producto
from Adapter.SQL.Valoracion import PostgrestValoracionRepository
from Adapter.SQL.Pago import PosgrestPagoRepository
from Adapter.SQL.PostgrestManager import get_db
from Domain.Tienda import Tienda

router = APIRouter(prefix="/valoracion", dependencies=[Depends(decodificarJWT)])

@router.post("/")
async def subir_valoracion(valoracion:Annotated[ValoracionSchema,Body(embed=True)], session = Depends(get_db)):
    repositoryvaloracion = PostgrestValoracionRepository(session)
    repositorypago =  PosgrestPagoRepository(session)
    servicio = SubirValoracionService(repositoryvaloracion,repositorypago)

    resultado = await servicio.subir(Valoracion(
        valoracion= valoracion.valoracion,
        usuario= Usuario(
            nombre= valoracion.usuario.nombre, apellido= valoracion.usuario.apellido, email= valoracion.usuario.email, imagenperfil= "xxx"
        ),
        producto= Producto(
            nombre= valoracion.producto.nombre, MIME= valoracion.producto.MIME, precio=valoracion.producto.precio,
            disponible= True, imagen= valoracion.producto.imagen, tienda=Tienda(
                nombre= valoracion.producto.tienda.nombre, logo= valoracion.producto.tienda.logo, paypal="xxx"
            )
        )
    ))

    if not resultado:
        raise HTTPException(status_code=400, detail="El usuario no puede valorar el producto")

    raise HTTPException(status_code=200, detail="Valoracion registrada")


@router.get("/{productoNombre}/{productoTienda}")
async def consultar_valoraciones(productoNombre:str, productoTienda: str, session = Depends(get_db)):
    repository = PostgrestValoracionRepository(session)
    servicio = ConsultarValoracionService(repository)
    valoraciones:list[Valoracion] = await servicio.consultar(productoNombre, productoTienda)

    respuesta = list(map( lambda valoracion: ValoracionSchema.model_validate(dataclasses.asdict(valoracion)), valoraciones))

    return respuesta

