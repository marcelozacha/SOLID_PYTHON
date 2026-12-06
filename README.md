## S.O.L.I.D. em Python com exemplo de uso para Engenharia de IA e Engenharia de Software

### Dependency Inversion Principle (DIP)
    Principio de Inversão de Dependencia

    O Dependency Inversion Principle (DIP), o "D" do SOLID, estabelece que módulos de alto nível (regras de negócio) não devem depender de módulos de baixo nível (detalhes de infraestrutura, como banco de dados ou APIs externas); ambos devem depender de abstrações (interfaces ou contratos). 
    Além disso, abstrações não devem depender de detalhes, mas sim os detalhes devem depender das abstrações. 
    Na prática, isso permite trocar implementações — como mudar de um banco relacional para um vetor ou injetar mocks em testes — sem alterar o núcleo da aplicação, geralmente viabilizado por Dependency Injection (DI) e Inversion of Control (IoC).

<br>
<br>

# Mostrar Exemplo pratico em C# e Python
| Aquivo | Aplicação Pratica |
| :--- | :--- |
| Principio_inversao_dependencia.py | Engenharia de SW BackEnd |
| DIP_EXEMPLO_IA_PROVIDER.py | Engenharia de IA |
| DIP_EXEMPLO_IA_PROVIDER2.py | Engenharia de IA |
| DIP_EXEMPLO_IA_FALLBACK.py | Engenharia de IA |

<br>
<br>

# Diferenciar DIP DI e IoC
    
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


### Liskov Substitution Principles (LSP)

...