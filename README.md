# S.O.L.I.D. em Python com exemplo de uso para Engenharia de IA e Engenharia de Software

<br>


S — Single Responsibility Principle (Princípio da Responsabilidade Única)

O — Open/Closed Principle (Princípio do Aberto/Fechado)

L — Liskov Substitution Principle (Princípio da Substituição de Liskov)

I — Interface Segregation Principle (Princípio da Segregação de Interface)

D — Dependency Inversion Principle (Princípio da Inversão de Dependência)

<br>

---

<br>
<br>

# Dependency Inversion Principle (DIP)

    Principio de Inversão de Dependencia

    O Dependency Inversion Principle (DIP), o "D" do SOLID, estabelece que módulos de alto nível (regras de negócio) não devem depender de módulos de baixo nível (detalhes de infraestrutura, como banco de dados ou APIs externas); ambos devem depender de abstrações (interfaces ou contratos). 
    Além disso, abstrações não devem depender de detalhes, mas sim os detalhes devem depender das abstrações. 
    Na prática, isso permite trocar implementações — como mudar de um banco relacional para um vetor ou injetar mocks em testes — sem alterar o núcleo da aplicação, geralmente viabilizado por Dependency Injection (DI) e Inversion of Control (IoC).

<br>
<br>

### Mostrar Exemplo pratico em C# e Python
| Aquivo | Aplicação Pratica |
| :--- | :--- |
| DIP.py | Engenharia de SW BackEnd |
| DIP_EXEMPLO_IA_PROVIDER.py | Engenharia de IA |
| DIP_EXEMPLO_IA_PROVIDER2.py | Engenharia de IA |
| DIP_EXEMPLO_IA_FALLBACK.py | Engenharia de IA |

<br>
<br>

### Diferenciar DIP, DI e IoC
    
    Na prática, DIP, IoC e DI resolvem o mesmo problema de acoplamento em camadas diferentes: o que deve depender de quê (DIP), quem passa a controlar o fluxo ou a criação (IoC) e como as dependências chegam até quem precisa delas (DI).


<br>

| Conceito | O que é na prática | Papel no código |
| :--- | :--- | :--- |
| **DIP** (*Dependency Inversion Principle*) | Princípio de design de arquitetura (o "D" do SOLID). | Define que regra de negócio e infraestrutura dependam de interfaces/contratos definidos pela camada de domínio, invertendo a direção clássica da dependência. |
| **IoC** (*Inversion of Control*) | Padrão ou princípio arquitetural de transferência de controle. | Inverte quem decide o fluxo ou instancia dependências: em vez de o seu código chamar/instanciar tudo, um *framework*, contêiner ou chamador assume esse controle. |
| **DI** (*Dependency Injection*) | Técnica concreta de fornec

<br>

    - DIP define o contrato: 
        um serviço de pedidos (OrderService) depende de uma interface PaymentGateway (ou VectorStore), e não diretamente de uma classe concreta como StripeClient ou FaissStore.
    - IoC inverte o controle: 
        em vez de OrderService escolher e instanciar o gateway de pagamento, a composição do sistema (ou um contêiner IoC) decide qual implementação entra em cena.
    - DI entrega a dependência: 
        o construtor de OrderService recebe PaymentGateway paymentGateway já instanciado — o que facilita trocar o provedor em produção ou injetar um mock nos testes unitários.

<br>
<br>

# Liskov Substitution Principles (LSP)

O LSP, o "L" de SOLID, afirma que objetos de uma classe derivada devem poder substituir objetos da classe base sem alterar a funcionamento correto do programa. 
Em outras palavras, se S é um subtipo de T, então objetos do tipo T podem ser substituídos por objetos do tipo S sem afetar o comportamento esperado do programa.


As classes derivadas devem implementar os métodos da classe base de forma consistente, garantindo que o comportamento esperado seja mantido.

    - Subclasse devem implementar os métodos da classe base com o mesmo nome, parâmetros e tipo de retorno exatamente como definido na classe base.
    - não devem lançar exceções inesperadas
    - devem manter as pré-condições e pós-condições do método da classe base, exemplo ambos métodos devem retornar uma string, não podem retornar None ou outro tipo de dado.
    - deve ter os mesmos métodos públicos da classe base, ou seja, não remover métodos da classe base
    - podem ter métodos adicionais, mas não devem alterar o comportamento dos métodos da classe base
    - em Python, não há suporte nativo para interfaces, mas podemos usar classes abstratas (ABC) e o módulo abc para definir métodos abstratos que devem se


<br>
<br>

### Mostrar Exemplo pratico em C# e Python
| Aquivo | Aplicação Pratica |
| :--- | :--- |
| LSP.py | Engenharia de SW BackEnd |
| LSP_EXEMPLO_IA.py | Engenharia de IA |
| LS_EXEMPLO_IA_EMBEDDING.py | Engenharia de IA |

<br>
<br>

# ISP (Interface Segregation Principle)

O "I" de  Solid, diz que nenhuma classe deve ser forçada a depender de métodos ou interfaces que ela não utiliza. 
Em vez de uma interface genérica e "inchada" que tenta cobrir tudo, vale mais a pena separar em contratos menores e específicos para cada capacidade real.

Se eu tivesse apenas uma interface para notificação: Notificador só com notificar(pedido). 
O problema de ISP aparece quando alguém começa a enfiar métodos de outros canais no mesmo contrato (ex.: enviar_push, enviar_whatsapp, gerar_recibo_pdf ou registrar_log_auditoria), 
obrigando NotificadorSMS a implementar métodos que não fazem sentido para ele, ou, levantar NotImplementedError. 

<br>
<br>

### Mostrar Exemplo pratico em C# e Python
| Aquivo | Aplicação Pratica |
| :--- | :--- |
| ISP.py | Engenharia de SW BackEnd |
| ISP_ORQUESTRADOR.py | Engenharia de IA |
| ISP_EXEMPLO_ IA_RAG.py | Engenharia de IA |

<br>
<br>

# OCP

O OCP (Open/Closed Principle) diz que uma classe deve estar aberta para extensão, mas fechada para modificação.
Isso significa que você deve ser capaz de adicionar novos comportamentos a uma classe sem alterar seu código-fonte existente, evitando assim a introdução de bugs em funcionalidades já testadas.
No contexto de processamento de pagamentos, o OCP é aplicado permitindo que novos métodos de pagamento sejam adicionados sem modificar a lógica existente de processamento de pedidos.
Por exemplo, se você quiser adicionar um novo método de pagamento, como PIX, você pode criar uma nova classe ProcessadorDePix que implementa a interface ProcessadorDePagamento, sem alterar as classes existentes como rocessadorDeCartao ou ProcessadorDeBoleto.
Isso mantém o código limpo, modular e fácil de manter, além de permitir que novas funcionalidades sejam adicionadas sem risco de quebrar o comportamento existente.
Na prática, quando surge um novo meio de pagamento (como PIX), você cria uma nova classe sem precisar sair alterando ProcessadorDePagamento nem reescrever a lógica principal de checkout ou notificação.
Com abc.ABC e @abstractmethod, o Python bloqueia a instanciação de subclasses incompletas já na criação. Além disso, encapsular o fluxo de pagamento + notificação em um serviço evita repetir processar e notificar oda vez que um pedido entra.

<br>
<br>

### Mostrar Exemplo pratico em C# e Python
| Aquivo | Aplicação Pratica |
| :--- | :--- |
| OCP.py | Engenharia de SW BackEnd |
| OCP_EXEMPLO_IA_RAG.py | Engenharia de IA |
| ISP_SRP_ISP_RAG.py | Engenharia de IA compinação de princípios |

<br>
<br>

# SRP

O SRP (Single Responsibility Principle) diz que uma classe ou módulo deve ter apenas um motivo para mudar — isto é, uma responsabilidade principal bem definida, sem misturar regras de domínio, persistência/auditoria e entrega de mensagens no mesmo lugar.

<br>
<br>

### Mostrar Exemplo pratico em C# e Python
| Aquivo | Aplicação Pratica |
| :--- | :--- |
| SRP.py | Engenharia de SW BackEnd |
| SRP_EXEMPLO_IA.py | Engenharia de IA |

<br>
<br>


---

## Referências

- Padrões de projetos Head First
- Curso Alura
- Curso de Python Pós Graduação - Especialização em Inteligência Artificial Aplicada UFPR
- Curso de Python Pós Graduação - Mestrado -  Inteligência Computacional - UTFPR