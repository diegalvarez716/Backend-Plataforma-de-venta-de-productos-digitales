
from Domain.Usuario import Usuario

from Application.Port.In.Usuario import GuardarUsuarioUseCase
from Application.Port.Out.Usuario import UsuarioRepository

class AutenticacionUsuarioService(GuardarUsuarioUseCase):
    def __init__(self, repository: UsuarioRepository):
        self.repository = repository

    async def registrar(self, usuario:Usuario) -> bool:
        consulta = await self.repository.consultar(usuario.email)

        resultado: bool = False

        print("El usuario existe: " + str(consulta))
        if consulta is None:
            print("el usuario no existe y se procede a guardarlo")
            resultado = await self.repository.guardar(usuario)

        return resultado

