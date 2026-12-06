'''
Exemplo de aplicação do Princípio de Substituição de Liskov (LSP) em Python.
O LSP afirma que objetos de uma classe derivada devem poder substituir objetos da classe base sem alterar a funcionamento correto do programa. 
Em outras palavras, se S é um subtipo de T, então objetos do tipo T podem ser substituídos por objetos do tipo S sem afetar o comportamento esperado do programa.


As classes derivadas devem implementar os métodos da classe base de forma consistente, garantindo que o comportamento esperado seja mantido.
    - Subclasse devem implementar os métodos da classe base com o mesmo nome, parâmetros e tipo de retorno exatamente como definido na classe base.
    - não devem lançar exceções inesperadas
    - devem manter as pré-condições e pós-condições do método da classe base, exemplo ambos métodos devem retornar uma string, não podem retornar None ou outro tipo de dado.
    - deve ter os mesmos métodos públicos da classe base, ou seja, não remover métodos da classe base
    - podem ter métodos adicionais, mas não devem alterar o comportamento dos métodos da classe base
    - em Python, não há suporte nativo para interfaces, mas podemos usar classes abstratas (ABC) e o módulo abc para definir métodos abstratos que devem ser implementados pelas subclasses.

Exemplos de LSP em Python podem ser encontrados em diversos contextos, como:
- Classes de pagamento (Cartão, Boleto, Pix) que implementam uma interface comum
- Classes de entrega (EntregaExpressa, EntregaNormal) que implementam uma interface comum
- Classes de veículos (Carro, Moto, Caminhão) que implementam uma interface comum

No exemplo abaixo, temos uma classe base Entrega e duas classes derivadas EntregaExpressa e EntregaNormal. Ambas implementam o método calcular_tempo_entrega, que retorna o tempo estimado de entrega.


Coisas pra fazer:
- Adicionar mais subclasses de Entrega, como EntregaInternacionalAviao e EntregaInternacionalNavio, que implementam o método calcular_tempo_entrega de forma diferente.
- Addicionar subclasse que viole o LSP, como EntregaInvalida, que não implementa o método calcular_tempo_entrega corretamente, para demonstrar o que acontece quando o LSP é violado.
- Comparar com outros principios SOLID, como o Princípio de Responsabilidade Única (SRP) e o Princípio de Inversão de Dependência (DIP), para mostrar como eles se complementam e ajudam a criar código mais robusto e flexível.
  OCP depende de LSP, pois se uma classe base é aberta para extensão, mas fechada para modificação, então as subclasses devem poder substituir a classe base sem alterar o comportamento esperado do programa.

-Dominio de entregas poderia:
 - separar rastreamento aplicando ISP (Interface Segregation Principle), criando uma interface de rastreamento separada, que poderia ser implementada por classes de entrega que suportam rastreamento, como EntregaExpressa e EntregaInternacionalAviao, mas não por classes de entrega que não suportam rastreamento, como EntregaNormal.
 - Simular nova entrega aplicando LSP e OCP 
 
'''

from abc import ABC, abstractmethod


class EntregaAbstrata(ABC):
    @abstractmethod
    def calcular_tempo_entrega(self) -> str:
        raise NotImplementedError("Este método deve ser implementado por subclasses.")
    @abstractmethod
    def mostrar_detalhes(self) -> str:
        raise NotImplementedError("Este método deve ser implementado por subclasses.")


class EntregaExpressa(EntregaAbstrata):
    def calcular_tempo_entrega(self) -> str:
        return "Entrega em 1 dia"
    def mostrar_detalhes(self) -> str:
        return "Entrega expressa com rastreamento em tempo real."


class EntregaNormal(EntregaAbstrata):
    def calcular_tempo_entrega(self) -> str:
        return "Entrega em 5 dias"
    def mostrar_detalhes(self) -> str:
        return "Entrega normal com rastreamento padrão."


class EntregaInternacionalAviao(EntregaAbstrata):
    def calcular_tempo_entrega(self) -> str:
        return "Entrega em 72 horas"
    def mostrar_detalhes(self) -> str:
        return "Entrega internacional avião com rastreamento completo."


class EntregaInternacionalNavio(EntregaAbstrata):
    def calcular_tempo_entrega(self) -> str:
        return "Entrega em 10 dias"
    def mostrar_detalhes(self) -> str:
        return "Entrega internacional navio com rastreamento completo."

# Exemplo de subclasse que viola o LSP, pois não implementa corretamente o método calcular_tempo_entrega com retorno de string, retornando None.

class EntregaInvalida(EntregaAbstrata):
    def calcular_tempo_entrega(self) -> str:
        return None  # Violando o LSP, pois não retorna uma string
    def mostrar_detalhes(self) -> str:
        return "Entrega inválida sem rastreamento."

# Exemplo de subclasse que viola o LSP, pois lança uma exceção inesperada no método calcular_tempo_entrega.

class EntregaInvalida2(EntregaAbstrata):    
    def calcular_tempo_entrega(self):
        raise Exception("Erro inesperado")  # Violando o LSP, pois lança uma exceção inesperada
    def mostrar_detalhes(self) -> str:
        return "Entrega inválida sem rastreamento."



def verificar_status_entrega(entrega: EntregaAbstrata) -> None:
    '''
    Função que verifica o status da entrega, demonstrando o Princípio de Substituição de Liskov.
    Recebe um objeto do tipo EntregaAbstrata (ou suas subclasses) e chama os métodos calcular_tempo_entrega e mostrar_detalhes.
    '''
    print(f"Tempo de entrega: {entrega.calcular_tempo_entrega()}")
    print(f"Detalhes: {entrega.mostrar_detalhes()}")


# Uso
entrega_expressa = EntregaExpressa()
entrega_normal = EntregaNormal()
entrega_internacional_aviao = EntregaInternacionalAviao()
entrega_internacional_navio = EntregaInternacionalNavio()

entrega_invalida = EntregaInvalida() # viola o LSP, pois não implementa corretamente o método calcular_tempo_entrega com retorno de string, retornando None.
entrega_invalida2 = EntregaInvalida2() # viola o LSP, pois lança uma exceção inesperada no método calcular_tempo_entrega.

verificar_status_entrega(entrega_expressa)
verificar_status_entrega(entrega_normal)
verificar_status_entrega(entrega_internacional_aviao)
verificar_status_entrega(entrega_internacional_navio)

verificar_status_entrega(entrega_invalida)  # viola o LSP, pois não implementa corretamente o método calcular_tempo_entrega com retorno de string, retornando None.

try:
    verificar_status_entrega(entrega_invalida2)  # viola o LSP, pois lança uma exceção inesperada no método calcular_tempo_entrega.
except Exception as e:
    print(f"Erro ao verificar entrega inválida 2: {e}")