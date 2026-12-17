from abc import ABC, abstractmethod
from Domain.Usuario import Usuario

class UsuarioRepository(ABC):
    @abstractmethod
    async def guardar(self, usuario: Usuario)->bool:...
    @abstractmethod
    async def consultar(self, email: str)-> Usuario|None:...