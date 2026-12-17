from abc import ABC
from Domain.Pago import Pago
from Application.Port.In.Pago import *
from Application.Port.Out.Pago import *

class RegistrarCompraService(RegistrarCompraUseCase):
    def __init__(self, repository:PagoRepository):
        self.repository = repository
        
    async def registrar(self, pago:Pago) -> bool:
        consulta = await self.repository.consultarPorCodigo(pago.codigo)
        
        resultado:bool = False
        
        if not consulta :
            resultado = await self.repository.guardar(pago)
            
        return resultado

class ConsultarComprasService(ConsultarComprasUseCase):
    def __init__(self, repositroy:PagoRepository):
        self.repositroy = repositroy

    async def consultar(self, usuario: str) -> list[Pago]:
        consulta = await self.repositroy.consultarPorUsuario(usuario)

        return consulta