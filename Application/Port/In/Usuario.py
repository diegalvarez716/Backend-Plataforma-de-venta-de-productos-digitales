from abc import ABC, abstractmethod
from Domain.Usuario import Usuario

class GuardarUsuarioUseCase(ABC):

    @abstractmethod
    async def registrar(self, usuario:Usuario) -> bool : ...