import boto3
from fastapi import HTTPException, APIRouter, Body, Depends
from typing import Annotated
from Adapter.API.Dependencies.Token import decodificarJWT
from Adapter.API.Schemas.Schemas import TiendaSchema
from Application.Service.Tienda import *
from Adapter.SQL.Tienda import PostgrestTiendaRepository
from Adapter.SQL.PostgrestManager import get_db
import os

router = APIRouter(prefix="/tienda", dependencies=[Depends(decodificarJWT)])
s3_client = boto3.client(
    "s3",
    aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY"),
    region_name="us-east-2",
)
bucket = "ventas-online-logostiendas"

@router.post("/")
async def registrar_tienda(tienda:Annotated[TiendaSchema, Body(embed= True)], session = Depends(get_db)):
    repository = PostgrestTiendaRepository(session)
    servicio = RegistrarTiendaService(repository)

    resultado = await servicio.registrar(Tienda(**tienda.model_dump()))

    if not resultado:
        raise HTTPException(status_code=400, detail="Tienda no registrada")

    clave_logo = f"{tienda.nombre}-logo"

    try:
        logo_tienda = s3_client.generate_presigned_url(
            "put_object",
            Params={"Bucket": bucket, "Key": clave_logo},
            ExpiresIn=604800,
        )
    except Exception as e:
        raise HTTPException(status_code=500)

    return {"status": 200, "logourl": logo_tienda}

@router.patch("/logo")
async def actualizar_logo(tienda:Annotated[str, Body(embed= True)], session = Depends(get_db)):

    repository = PostgrestTiendaRepository(session)
    servicio = ActualizarTiendaService(repository)

    resultado = await servicio.actualizar(tienda)

    if not resultado:
        raise HTTPException(status_code=500, detail="logo no actualizado")

    raise HTTPException(status_code=200, detail="logo actualizado")


