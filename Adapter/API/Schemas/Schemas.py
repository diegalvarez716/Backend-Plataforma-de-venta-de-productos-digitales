import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Annotated

from pydantic import BaseModel, ConfigDict, Field, AfterValidator

MIME_REGEX = re.compile(
    r"^[a-zA-Z0-9!#$&^_.+-]+/[a-zA-Z0-9!#$&^_.+-]+(?:\s*;\s*[a-zA-Z0-9!#$&^_.+-]+=(?:[a-zA-Z0-9!#$&^_.+-]+|\"[^\"]*\"))*$"
)

def validate_mime_type(value: str) -> str:
    cleaned = value.strip()
    if not MIME_REGEX.fullmatch(cleaned):
        raise ValueError(f"Formato de tipo MIME inválido: '{value}'")

    # Separar type/subtype y normalizar a minúsculas
    parts = cleaned.split(";")
    main_type = parts[0].strip().lower()
    params = [p.strip() for p in parts[1:] if p.strip()]

    return "; ".join([main_type, *params]) if params else main_type

MimeType = Annotated[str, AfterValidator(validate_mime_type)]


class PagoSchema(BaseModel):
    codigo:str
    monto:float=Field(ge=0)
    fecha:datetime
    pagador: UsuarioSchema
    producto:ProductoSchema
    model_config = ConfigDict(from_attributes=True)

class ProductoSchema(BaseModel):
    nombre: str
    MIME: MimeType
    precio: float= Field(ge=0)
    disponible:bool = Field(default=False)
    imagen: bool = Field(default=False)
    tienda: TiendaSchema = field(
         repr=False
    )
    model_config = ConfigDict(from_attributes=True)

class TiendaSchema(BaseModel):
    nombre: str
    logo: bool = Field(
        default=False,
        repr=False
    )
    paypal: str

    model_config = ConfigDict(from_attributes=True)

class UsuarioSchema(BaseModel):
    nombre: str
    apellido: str
    email: str
    imagenperfil: str

    tienda: Optional[TiendaSchema] = field(
        default=None, repr=False
    )

    model_config = ConfigDict(from_attributes=True)

class ValoracionSchema(BaseModel):
    valoracion: int = Field(ge=0, le=5)
    usuario: UsuarioSchema
    producto: ProductoSchema
    model_config = ConfigDict(from_attributes=True)
