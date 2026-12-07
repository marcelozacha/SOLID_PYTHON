'''
    Exemplo de aplicação do OCP em um sistema de processamento de pagamentos
    O OCP (Open/Closed Principle) diz que uma classe deve estar aberta para extensão, mas fechada para modificação.
    Isso significa que você deve ser capaz de adicionar novos comportamentos a uma classe sem alterar seu código-fonte existente, evitando assim a introdução de bugs em funcionalidades já testadas.
    No contexto de processamento de pagamentos, o OCP é aplicado permitindo que novos métodos de pagamento sejam adicionados sem modificar a lógica existente de processamento de pedidos.
    Por exemplo, se você quiser adicionar um novo método de pagamento, como PIX, você pode criar uma nova classe ProcessadorDePix que implementa a interface ProcessadorDePagamento, sem alterar as classes existentes como ProcessadorDeCartao ou ProcessadorDeBoleto.
    Isso mantém o código limpo, modular e fácil de manter, além de permitir que novas funcionalidades sejam adicionadas sem risco de quebrar o comportamento existente.

    Na prática, quando surge um novo meio de pagamento (como PIX), você cria uma nova classe sem precisar sair alterando ProcessadorDePagamento nem reescrever a lógica principal de checkout ou notificação.

    Com abc.ABC e @abstractmethod, o Python bloqueia a instanciação de subclasses incompletas já na criação. Além disso, encapsular o fluxo de pagamento + notificação em um serviço evita repetir processar e notificar toda vez que um pedido entra.


    - Extensão sem tocar no núcleo: ProcessadorDePix entra no fluxo sem modificar ProcessadorDePagamento ou CheckoutService.
    - Contrato explícito com ABC: Se alguém criar um ProcessadorDeCripto esquecendo processar, o Python avisa imediatamente ao instanciar, em vez de estourar NotImplementedError só quando a chamada acontecer.
    - Comportamento variado por meio de pagamento: O boleto marca "aguardando pagamento" e o cartão/PIX marcam "pago", mantendo o CheckoutService genérico e intacto.
'''

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Pedido:
    cliente: str
    total: float
    status: str = "pendente"

    def atualizar_status(self, novo_status: str) -> None:
        self.status = novo_status


class NotificadorBase(ABC):
    @abstractmethod
    def notificar(self, pedido: Pedido) -> None:
        pass


class NotificadorConsole(NotificadorBase):
    def notificar(self, pedido: Pedido) -> None:
        print(f"[NOTIFICAÇÃO] {pedido.cliente}: pedido de R$ {pedido.total:.2f} está '{pedido.status}'.")


# Aberto para extensão via novas subclasses; fechado para modificação do contrato
class ProcessadorDePagamento(ABC):
    @abstractmethod
    def processar(self, pedido: Pedido) -> None:
        pass


class ProcessadorDeCartao(ProcessadorDePagamento):
    def processar(self, pedido: Pedido) -> None:
        print(f"Processando pagamento por cartão de R$ {pedido.total:.2f} para {pedido.cliente}...")
        pedido.atualizar_status("pago")


class ProcessadorDeBoleto(ProcessadorDePagamento):
    def processar(self, pedido: Pedido) -> None:
        print(f"Processando pagamento por boleto de R$ {pedido.total:.2f} para {pedido.cliente}...")
        pedido.atualizar_status("aguardando pagamento")


# Novo meio de pagamento adicionado SEM alterar ProcessadorDePagamento nem CheckoutService
class ProcessadorDePix(ProcessadorDePagamento):
    def processar(self, pedido: Pedido) -> None:
        print(f"Gerando QR Code PIX de R$ {pedido.total:.2f} para {pedido.cliente}...")
        pedido.atualizar_status("pago")


class CheckoutService:
    def __init__(self, notificador: NotificadorBase) -> None:
        self.notificador = notificador

    def finalizar(self, pedido: Pedido, processador: ProcessadorDePagamento) -> None:
        processador.processar(pedido)
        self.notificador.notificar(pedido)


# Uso
notificador = NotificadorConsole()
checkout = CheckoutService(notificador)

pedido_maria = Pedido("Maria", 200.00)
checkout.finalizar(pedido_maria, ProcessadorDeCartao())

pedido_carlos = Pedido("Carlos", 300.00)
checkout.finalizar(pedido_carlos, ProcessadorDeBoleto())

pedido_ana = Pedido("Ana", 150.00)
checkout.finalizar(pedido_ana, ProcessadorDePix())
