from authlib.integrations.base_client import OAuthError
from fastapi import Request, HTTPException, APIRouter, Depends
from requests import session
from starlette import status
from authlib.integrations.starlette_client import OAuth
from Adapter.API.Dependencies import Token
from Application.Service.Usuario import AutenticacionUsuarioService
from Domain.Usuario import Usuario
from Adapter.SQL.Usuario import PostgrestUsuarioRepository
from Adapter.SQL.PostgrestManager import get_db
import os

router = APIRouter()
oauth = OAuth()
oauth.register(
    name="google",
    client_id=os.environ.get("GOOGLE_CLIENT_ID"),
    client_secret=os.environ.get("GOOGLE_CLIENT_SECRECT_KEY"),
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)

@router.get("/auth/google/login")
async def google_login(request: Request):
    redirect_uri = request.url_for("google_callback")
    try:
        return await oauth.google.authorize_redirect(request, redirect_uri)
    except Exception as e:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"Error de conexion en el servidor")


@router.get("/auth/google/callback", name="google_callback")
async def google_callback(request: Request, session = Depends(get_db)):

        try:
            token = await oauth.google.authorize_access_token(request)
        except OAuthError as e:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Error de OAuth: {e.error}")

        info = token.get("userinfo")

        if not info or not info.get("email_verified"):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Email de Google no verificado")

        servicio = AutenticacionUsuarioService(PostgrestUsuarioRepository(session))
        usuario = Usuario(
            nombre=info["given_name"], apellido=info["family_name"], email=info["email"], imagenperfil=info["picture"]
        )

        try:
            resultado = await servicio.registrar(usuario)
        except Exception as e:
            raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Error interno al registrar usuario")

        if not resultado:
            return {
                "statusCode": status.HTTP_208_ALREADY_REPORTED,
                "Token": Token.crearJWT(usuario)
            }

        return {
            "statusCode": status.HTTP_201_CREATED,
            "Token": Token.crearJWT(usuario)
        }




