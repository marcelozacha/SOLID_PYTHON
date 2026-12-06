'''
Exemplo de aplicação do DIP (Dependency Inversion Principle) com LLMs (Large Language Models).
Exemplo de pedidos, SistemaDePedidos (módulo de alto nível) não instancia ProcessadorCartao ou ProcessadorPix diretamente; 
ele depende da abstração ProcessadorDeMetodoPagamento.    

'''

class Usuario:
    def __init__(self, nome, email):
        self.nome = nome
        self.email = email
    
    def buscar_usuario(self):
        return f"Usuário: {self.nome}, Email: {self.email}"

class Pedido:
    def __init__(self, usuario, total):
        self.usuario = usuario
        self.total = total

# Implementação do Princípio da Inversão de Dependência (DIP - Dependency Inversion Principle)
class ProcessadorDeMetodoPagamento:
    def processar_pagamento(self, pedido):
        raise NotImplementedError

class ProcessadorCartao(ProcessadorDeMetodoPagamento):
    def processar_pagamento(self, pedido):
        print(f"Processando pagamento com cartão no valor de R${pedido.total:.2f}.")

class ProcessadorBoleto(ProcessadorDeMetodoPagamento):
    def processar_pagamento(self, pedido):
        print(f"Processando pagamento com boleto no valor de R${pedido.total:.2f}.")   

class ProcessadorPayPal(ProcessadorDeMetodoPagamento):
    def processar_pagamento(self, pedido):
        print(f"Processando pagamento com PayPal no valor de R${pedido.total:.2f}.")

class ProcessadorPix(ProcessadorDeMetodoPagamento):
    def processar_pagamento(self, pedido):
        print(f"Processando pagamento com Pix no valor de R${pedido.total:.2f}.")


class SistemaDePedidos:
    def __init__(self, processador: ProcessadorDeMetodoPagamento):
        self.processador = processador

    def realizar_pedido(self, usuario, total):
        pedido = Pedido(usuario, total)
        print(f"Pedido realizado por {usuario.nome} no valor de R${pedido.total:.2f}.")
        self.processador.processar_pagamento(pedido)


# Como usar
usuario = Usuario("Marcelo", "marcelo@example.com")

metodo_pagamento_cartao = SistemaDePedidos(ProcessadorCartao())
metodo_pagamento_cartao.realizar_pedido(usuario, 100.00)

metodo_pagamento_boleto = SistemaDePedidos(ProcessadorBoleto())
metodo_pagamento_boleto.realizar_pedido(usuario, 200.00)

metodo_pagamento_paypal = SistemaDePedidos(ProcessadorPayPal())
metodo_pagamento_paypal.realizar_pedido(usuario, 300.00)

metodo_pagamento_pix = SistemaDePedidos(ProcessadorPix())
metodo_pagamento_pix.realizar_pedido(usuario, 400.00)