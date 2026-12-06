'''
ISP (Interface Segregation Principle) diz que nenhuma classe deve ser forçada a depender de métodos ou interfaces que ela não utiliza. 
Em vez de uma interface genérica e "gorda" que tenta cobrir tudo, vale mais a pena separar em contratos menores e específicos para cada capacidade real.

Se eu tivesse apenas uma interface para notificação, Notificador só com notificar(pedido). 
O problema de ISP aparece quando alguém começa a enfiar métodos de outros canais no mesmo contrato (ex.: enviar_push, enviar_whatsapp, gerar_recibo_pdf ou registrar_log_auditoria), 
obrigando NotificadorSMS a implementar métodos que não fazem sentido para ele, ou, levantar NotImplementedError.


Sem métodos vazios ou exceções artificiais: 
- NotificadorSMS não precisa herdar enviar_push nem colocar pass / raise NotImplementedError(...) para satisfazer uma interface ampla.
- Composição por necessidade: Se uma classe precisa de e-mail e SMS, ela herda NotificadorEmailBase e NotificadorSMSBase. Se amanhã surgir NotificadorPushBase, as classes existentes não são tocadas.
- Dados explícitos no domínio: Pedido carrega Cliente, status e tipo_pagamento, permitindo que o código chamador decida qual canal acionar sem acoplar o contrato da interface ao tipo de pagamento.


Exemplos de pedidos, SistemaDePedidos (módulo de alto nível) não instancia ProcessadorCartao ou ProcessadorPix diretamente;
ele depende da abstração ProcessadorDeMetodoPagamento.

- Criar um orquestrador por tipo de pagamento, que recebe o pedido e decide qual notificador acionar, sem precisar conhecer detalhes de implementação de cada notificador.
- comparar ISO com DIP no mesmo contexto: ambos promovem desacoplamento, mas DIP foca em dependências de alto nível e baixo nível, enquanto ISP foca em contratos de interface mais finos e específicos.

'''

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class TipoPagamento(str, Enum):
    CARTAO = "cartao"
    BOLETO = "boleto"
    PIX = "pix"


@dataclass(frozen=True) # frozen para tornar imutável, evitando alterações acidentais
class Cliente:
    nome: str
    email: str | None = None
    telefone: str | None = None
    device_token: str | None = None


@dataclass   # essa é uma classe pode ser mudada, por exemplo, para atualizar status do pedido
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


# Implementações concretas focadas apenas no que suportam
class NotificadorEmail(NotificadorEmailBase):
    def enviar_email(self, pedido: Pedido) -> None:
        if not pedido.cliente.email:
            print(f"[AVISO] Cliente {pedido.cliente.nome} sem e-mail para pedido {pedido.id}.")
            return
        print(
            f"[E-MAIL -> {pedido.cliente.email}] Cliente: {pedido.cliente.nome} | "
            f"Pedido {pedido.id} ({pedido.tipo_pagamento.value}): {pedido.status}."
        )


class NotificadorSMS(NotificadorSMSBase):
    def enviar_sms(self, pedido: Pedido) -> None:
        if not pedido.cliente.telefone:
            print(f"[AVISO] Cliente {pedido.cliente.nome} sem telefone para pedido {pedido.id}.")
            return
        print(
            f"[SMS -> {pedido.cliente.telefone}] Cliente: {pedido.cliente.nome} | "
            f"Pedido {pedido.id} ({pedido.tipo_pagamento.value}): {pedido.status}."
        )


# Exemplo de classe que combina dois contratos sem ser forçada a implementar Push
class NotificadorMulticanalBasico(NotificadorEmailBase, NotificadorSMSBase):
    def enviar_email(self, pedido: Pedido) -> None:
        print(f"[MULTICANAL/E-MAIL -> {pedido.cliente.email}] Pedido {pedido.id}: {pedido.status}.")

    def enviar_sms(self, pedido: Pedido) -> None:
        print(f"[MULTICANAL/SMS -> {pedido.cliente.telefone}] Pedido {pedido.id}: {pedido.status}.")


# Uso
cliente_ana = Cliente(nome="Ana Souza", email="ana@exemplo.com", telefone="+5541999990001")
cliente_bruno = Cliente(nome="Bruno Lima", telefone="+5541999990002")

pedido_cartao = Pedido(
    id="PED-101",
    cliente=cliente_ana,
    status="aprovado",
    tipo_pagamento=TipoPagamento.CARTAO,
)

pedido_boleto = Pedido(
    id="PED-102",
    cliente=cliente_bruno,
    status="aguardando pagamento",
    tipo_pagamento=TipoPagamento.BOLETO,
)

notificador_email = NotificadorEmail()
notificador_sms = NotificadorSMS()
notificador_multi = NotificadorMulticanalBasico()

notificador_email.enviar_email(pedido_cartao)
notificador_sms.enviar_sms(pedido_boleto)

notificador_multi.enviar_email(pedido_cartao)
notificador_multi.enviar_sms(pedido_boleto)
