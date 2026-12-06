'''
    Orquestrador de notificações baseado no ISP (Interface Segregation Principle).
    o despachante recebe apenas as interfaces segregadas que ele realmente precisa coordenar (ex.: NotificadorEmailBase, NotificadorSMSBase, NotificadorPushBase) 
    e verifica via isinstance se o notificador fornecido suporta o canal escolhido.
    Faz a segregação por canal de notificação, evitando que o despachante dependa de métodos que ele não precisa.

- Cada dependência é opcional e tipada pela interface mínima: 
    DespachanteNotificacao não exige que você passe um objeto com 5 métodos se só vai usar e-mail e SMS.
- Regra de negócio separada do transporte: 
    _escolher_canal decide o canal com base em status e tipo_pagamento, enquanto as classes Notificador*Base cuidam apenas da entrega.
- Troca de implementação sem quebrar o despachante: 
    Você pode passar NotificadorPush() ou NotificadorMulticanal() no slot de push sem alterar DespachanteNotificacao.


Modificações possíveis:
- Suportar multiplos canais por pedido, por exemplo, enviar e-mail + push para o mesmo pedido.
- Adicionar log de falhas, retries, ou fallback para outro canal caso o principal falhe.

'''

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class TipoPagamento(str, Enum):
    CARTAO = "cartao"
    BOLETO = "boleto"
    PIX = "pix"


@dataclass(frozen=True)
class Cliente:
    nome: str
    email: str | None = None
    telefone: str | None = None
    device_token: str | None = None


@dataclass
class Pedido:
    id: str
    cliente: Cliente
    status: str
    tipo_pagamento: TipoPagamento


# Interfaces segregadas (ISP)
class NotificadorEmailBase(ABC):
    @abstractmethod
    def enviar_email(self, pedido: Pedido) -> None:
        pass


class NotificadorSMSBase(ABC):
    @abstractmethod
    def enviar_sms(self, pedido: Pedido) -> None:
        pass


class NotificadorPushBase(ABC):
    @abstractmethod
    def enviar_push(self, pedido: Pedido) -> None:
        pass


# Implementações concretas
class NotificadorEmail(NotificadorEmailBase):
    def enviar_email(self, pedido: Pedido) -> None:
        if not pedido.cliente.email:
            print(f"[AVISO] Cliente {pedido.cliente.nome} sem e-mail para pedido {pedido.id}.")
            return
        print(
            f"[E-MAIL -> {pedido.cliente.email}] Pedido {pedido.id} "
            f"({pedido.tipo_pagamento.value}): {pedido.status}."
        )


class NotificadorSMS(NotificadorSMSBase):
    def enviar_sms(self, pedido: Pedido) -> None:
        if not pedido.cliente.telefone:
            print(f"[AVISO] Cliente {pedido.cliente.nome} sem telefone para pedido {pedido.id}.")
            return
        print(
            f"[SMS -> {pedido.cliente.telefone}] Pedido {pedido.id} "
            f"({pedido.tipo_pagamento.value}): {pedido.status}."
        )


class NotificadorPush(NotificadorPushBase):
    def enviar_push(self, pedido: Pedido) -> None:
        if not pedido.cliente.device_token:
            print(f"[AVISO] Cliente {pedido.cliente.nome} sem device_token para pedido {pedido.id}.")
            return
        print(
            f"[PUSH -> {pedido.cliente.device_token}] Pedido {pedido.id} "
            f"({pedido.tipo_pagamento.value}): {pedido.status}."
        )


class NotificadorMulticanal(NotificadorEmailBase, NotificadorSMSBase, NotificadorPushBase):
    def enviar_email(self, pedido: Pedido) -> None:
        print(f"[MULTI/E-MAIL -> {pedido.cliente.email}] Pedido {pedido.id}: {pedido.status}.")

    def enviar_sms(self, pedido: Pedido) -> None:
        print(f"[MULTI/SMS -> {pedido.cliente.telefone}] Pedido {pedido.id}: {pedido.status}.")

    def enviar_push(self, pedido: Pedido) -> None:
        print(f"[MULTI/PUSH -> {pedido.cliente.device_token}] Pedido {pedido.id}: {pedido.status}.")


# Despachante focado apenas em rotear conforme status e tipo_pagamento
class DespachanteNotificacao:
    def __init__(
        self,
        email_notificador: NotificadorEmailBase | None = None,
        sms_notificador: NotificadorSMSBase | None = None,
        push_notificador: NotificadorPushBase | None = None,
    ) -> None:
        self.email_notificador = email_notificador
        self.sms_notificador = sms_notificador
        self.push_notificador = push_notificador

    def _escolher_canal(self, pedido: Pedido) -> str:
        # Boleto aguardando pagamento costuma exigir link/instrução detalhada por e-mail
        if pedido.tipo_pagamento == TipoPagamento.BOLETO and pedido.status == "aguardando pagamento":
            return "email"
        # PIX aprovado pode ir por push rápido para o app
        if pedido.tipo_pagamento == TipoPagamento.PIX and pedido.status == "aprovado":
            return "push"
        # Cartão aprovado ou falhas/alertas rápidos podem usar SMS
        if pedido.tipo_pagamento == TipoPagamento.CARTAO and pedido.status in {"aprovado", "recusado"}:
            return "sms"
        return "email"

    def despachar(self, pedido: Pedido) -> None:
        canal = self._escolher_canal(pedido)

        if canal == "email" and isinstance(self.email_notificador, NotificadorEmailBase):
            self.email_notificador.enviar_email(pedido)
        elif canal == "sms" and isinstance(self.sms_notificador, NotificadorSMSBase):
            self.sms_notificador.enviar_sms(pedido)
        elif canal == "push" and isinstance(self.push_notificador, NotificadorPushBase):
            self.push_notificador.enviar_push(pedido)
        else:
            print(f"[AVISO] Nenhum notificador compatível configurado para o canal '{canal}'.")


# Uso
cliente_ana = Cliente(
    nome="Ana Souza",
    email="ana@exemplo.com",
    telefone="+5541999990001",
    device_token="tok_ana_987",
)
cliente_bruno = Cliente(nome="Bruno Lima", email="bruno@exemplo.com", telefone="+5541999990002")

pedido_pix = Pedido("PED-201", cliente_ana, "aprovado", TipoPagamento.PIX)
pedido_boleto = Pedido("PED-202", cliente_bruno, "aguardando pagamento", TipoPagamento.BOLETO)
pedido_cartao = Pedido("PED-203", cliente_ana, "aprovado", TipoPagamento.CARTAO)

# Pode receber implementações isoladas ou uma classe multicanal
despachante = DespachanteNotificacao(
    email_notificador=NotificadorEmail(),
    sms_notificador=NotificadorSMS(),
    push_notificador=NotificadorMulticanal(),
)

despachante.despachar(pedido_pix)
despachante.despachar(pedido_boleto)
despachante.despachar(pedido_cartao)
