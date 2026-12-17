import boto3
import dataclasses
from fastapi import HTTPException, APIRouter, Body, Depends
from fastapi.params import Query
from typing import Annotated
from starlette.requests import Request
from Adapter.API.Dependencies.Token import decodificarJWT
from Adapter.API.Schemas.Schemas import ProductoSchema
from Application.Service.Producto import *
from Domain.Producto import Producto
from Adapter.SQL.Producto import PostgrestProductoRepository
from Adapter.SQL.Pago import PosgrestPagoRepository
from Adapter.SQL.PostgrestManager import get_db
import os

from Domain.Tienda import Tienda

router = APIRouter(prefix="/producto", dependencies=[Depends(decodificarJWT)])
s3_client = boto3.client(
    "s3",
    aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY"),
    region_name="us-east-2",
)
bucket_productos ="ventas-online-productos"
bucket_imagenes_productos = "ventas-online-imagenesproductos"

@router.post("/")
async def registrar_producto(producto:Annotated[ProductoSchema,Body(embed=True)], session = Depends(get_db)):

    repository = PostgrestProductoRepository(session)
    servicio = RegistrarProductoService(repository)

    resultado = await servicio.registrar(Producto(
        nombre=producto.nombre, MIME = producto.MIME, precio= producto.precio, disponible= producto.disponible,
        imagen=producto.imagen, tienda= Tienda(
            nombre= producto.tienda.nombre, logo= producto.tienda.logo, paypal=producto.tienda.paypal
        )
    ))

    if not resultado:
        raise HTTPException(status_code=500, detail="Error al registrar producto")

    clave_producto = f"{producto.tienda.nombre}-{producto.nombre}"
    clave_imagen = f"{producto.tienda.nombre}-{producto.nombre}"
    try:
        producto_presigned_url = s3_client.generate_presigned_url(
            "put_object",
            Params={"Bucket": bucket_productos, "Key": clave_producto, "ContentType": producto.MIME},
            ExpiresIn=604800,
        )
        imagen_presigned_url = s3_client.generate_presigned_url(
            "put_object",
            Params={"Bucket": bucket_imagenes_productos, "Key": clave_imagen},
            ExpiresIn=604800,
        )
        return {"producto_upload_url": producto_presigned_url, "imagen_upload_url": imagen_presigned_url}
    except Exception as e:
        print(e)
    raise HTTPException(status_code=500, detail="Error al generar presigned url")

@router.patch("/")
async def subir_producto(producto:Annotated[ProductoSchema,Body(embed=True)], session = Depends(get_db)):

    repository = PostgrestProductoRepository(session)
    servicio = SubirProductoService(repository)
    resultado = await servicio.subir(Producto(
        nombre=producto.nombre, MIME = producto.MIME, precio= producto.precio, disponible= producto.disponible,
        imagen=producto.imagen, tienda= Tienda(
            nombre= producto.tienda.nombre, logo= producto.tienda.logo, paypal=producto.tienda.paypal
        )
    ))

    if not resultado:
        raise HTTPException(status_code=500, detail="Error al subir producto")

    raise HTTPException(status_code=200, detail="Producto subido")

@router.patch("/imagen")
async def actualizar_imagen(productoNombre:Annotated[str,Body(embed=True)], productoTienda:Annotated[str,Body(embed=True)],session = Depends(get_db)):
    repository = PostgrestProductoRepository(session)
    servicio = ActualizarImagenService(repository)
    resultado = await servicio.actualizar(productoNombre, productoTienda)

    if not resultado:
        raise HTTPException(status_code=500, detail="Error al Actualizar imagen de producto")

    raise HTTPException(status_code=200, detail="Imagen Actualizada")

@router.get("/descarga/{productoNombre}/{productoTienda}")
async def descargar_producto(request: Request,productoNombre:str, productoTienda:str, session = Depends(get_db)):

    pagorepository = PosgrestPagoRepository(session)
    productorepository = PostgrestProductoRepository(session)
    producto = await productorepository.consultarPorNombreyTienda(productoTienda, productoNombre)
    if not producto:
        raise HTTPException(status_code=400, detail="producto no existe")

    pago = await pagorepository.consultarPorUsuarioyProducto(request.state.email, producto)
    if not pago:
        raise HTTPException(status_code=400, detail="producto no comprado")

    clave = f"{productoTienda}-{productoNombre}"
    try:
        presigned_url = s3_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": bucket_productos, "Key": clave},
            ExpiresIn=50,
        )
        return {"download_url": presigned_url}
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Error al generar presigned url")



@router.get("/{nombre}")
async def buscar_producto(nombre:str,
                          tienda:Annotated[str|None, Query()]= None,
                          skip: Annotated[int, Query(ge=0,)] = 0,
                          limit:Annotated[int, Query(ge=1, le=100,)] =10,
                          session = Depends(get_db)):
    repository = PostgrestProductoRepository(session)
    servicio1 = BuscarProductosService(repository)
    servicio2 = BuscarProductoService(repository)

    if tienda is None:
        productos:list[Producto] = await servicio1.buscar(producto=nombre, skip=skip, limit=limit)
    else:
        producto: Producto | None = await servicio2.buscar(producto=nombre ,tienda=tienda)
        return producto

    resultado = list(map(lambda x: ProductoSchema.model_validate(dataclasses.asdict(x)),productos))

    return resultado











