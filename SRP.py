'''
O SRP (Single Responsibility Principle) diz que uma classe ou módulo deve ter apenas um motivo para mudar — isto é, uma responsabilidade principal bem definida, sem misturar regras de domínio, persistência/auditoria e entrega de mensagens no mesmo lugar.

Separando responsabilidades com ABC em Usuario, Pedido e Notificador

    - Entidades (Usuario, Pedido) focadas apenas em estado e invariantes do domínio, cuidam apenas dos dados e validações do próprio estado(atualizar_email, atualizar_status) e não conhecem o print de log, banco de dados ou fila de mensagens.
    - Contratos (NotificadorBase, RegistradorEventoBase) segregados por responsabilidade, cuidam apenas de suas respectivas tarefas como entregar uma mensagem ao usuario, RegistradorEventoBase cuida de registrar/auditar.
    - Implementações concretas (NotificadorConsole, RegistradorLogConsole) para saída e auditoria.
    - Caso de uso (ProcessadorPedido) coordena a mudança de estado e fluxo deconfirmação de pagamento, registar o evento e notificação e registro, sem misturar responsabilidades.

Código de exemplo de uso no final demonstra a separação clara de responsabilidades, mantendo cada classe focada em uma única tarefa.


'''

from abc import ABC, abstractmethod
from dataclasses import dataclass


# 1. Entidades / Modelos (focados apenas em estado e invariantes do domínio)
@dataclass
class Usuario:
    nome: str
    email: str

    def atualizar_email(self, novo_email: str) -> None:
        if "@" not in novo_email:
            raise ValueError("E-mail inválido.")
        self.email = novo_email


@dataclass
class Pedido:
    usuario: Usuario
    total: float
    status: str = "pendente"

    def atualizar_status(self, novo_status: str) -> None:
        if self.total <= 0:
            raise ValueError("Pedido com total inválido não pode mudar de status.")
        self.status = novo_status


# 2. Contratos segregados por responsabilidade
class NotificadorBase(ABC):
    @abstractmethod
    def notificar(self, usuario: Usuario, mensagem: str) -> None:
        pass


class RegistradorEventoBase(ABC):
    @abstractmethod
    def registrar(self, evento: str) -> None:
        pass


# 3. Implementações concretas de saída e auditoria
class NotificadorConsole(NotificadorBase):
    def notificar(self, usuario: Usuario, mensagem: str) -> None:
        print(f"Notificando {usuario.nome} ({usuario.email}): {mensagem}")


class RegistradorLogConsole(RegistradorEventoBase):
    def registrar(self, evento: str) -> None:
        print(f"[LOG] {evento}")


# 4. Caso de uso / Serviço (coordena a mudança de estado, notificação e registro)
class ProcessadorPedido:
    def __init__(
        self,
        notificador: NotificadorBase,
        registrador: RegistradorEventoBase | None = None,
    ) -> None:
        self.notificador = notificador
        self.registrador = registrador

    def confirmar_pagamento(self, pedido: Pedido) -> None:
        pedido.atualizar_status("pago")

        if self.registrador is not None:
            self.registrador.registrar(
                f"Pedido de {pedido.usuario.nome} (R$ {pedido.total:.2f}) marcado como '{pedido.status}'."
            )

        self.notificador.notificar(pedido.usuario, "Seu pedido foi pago com sucesso!")


# Uso
usuario = Usuario("Marcelo", "marcelo@example.com")
pedido = Pedido(usuario, 150.00)

processador = ProcessadorPedido(
    notificador=NotificadorConsole(),
    registrador=RegistradorLogConsole(),
)

processador.confirmar_pagamento(pedido)
