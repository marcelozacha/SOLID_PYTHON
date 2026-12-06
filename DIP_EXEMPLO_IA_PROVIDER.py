'''
Exemplo de aplicação do DIP (Dependency Inversion Principle) com LLMs (Large Language Models).
Neste exemplo, o módulo de alto nível (AssistenteTecnico) depende de uma abstração (ProvedorLLM) e não de implementações concretas de baixo nível (ProvedorOpenAI, ProvedorOllamaLocal, ProvedorAnthropic).
Isso permite que o AssistenteTecnico funcione com qualquer provedor de LLM, promovendo flexibilidade e facilidade de manutenção.

Em IA Generativa, o cenário mais comum para aplicar o DIP (Dependency Inversion Principle) é isolar o provedor de LLM (OpenAI, Anthropic, Gemini, Ollama local, etc.) do restante da aplicação. 
Sem isso, trocar de modelo ou alternar entre API na nuvem e modelo local vira uma refatoração espalhada por prompts, chains, agents ou services.

Trocar de modelo/API    - basta injetar uma nova implementação em AssistenteTecnico, sem alterar o código do módulo de alto nível.
Fallback/Router         - um orquestrador pode testar provedor openAI, se falhar, tentar Ollama local, se falhar, tentar Anthropic, etc. 
Teste Unitário          - é possível criar mocks, criando um ProvedorFake em memória sem chamar API real, para testar AssistenteTecnico sem depender de chamadas externas.
Contratos internos      - a abstração ProvedorLLM define o contrato de entrada/saída, permitindo que diferentes implementações sigam o mesmo padrão, facilitando a integração e manutenção do código.
                          exemplo campos diferentes por sdk(choices[0].message.content, choices[0].text, choices[0].response, etc.) podem ser mapeados para o mesmo RespostaLLM.


O mesmo principio de inversão de dependência pode ser aplicado em outros contextos, como:
    
    - Vector Stores (FAISS, Milvus, Weaviate, etc.) - abstrair o banco vetorial, interface de busca e indexação para permitir troca de backend sem alterar o código de alto nível.
                                                      RespositorioVetorial, RepositorioVetorialFAISS, RepositorioVetorialMilvus, RepositorioVetorialWeaviate, etc.  
    
    - Embeddings (OpenAI, Cohere, HuggingFace, etc.) - abstrair a interface de geração de embeddings para permitir troca de provedor sem alterar o código de alto nível, isolando modelos locais de APIs online.
                                                       GeradorEmbeddings, GeradorEmbeddingsOpenAI, GeradorEmbeddingsCohere, GeradorEmbeddingsHuggingFace, etc. 

    - Observabilidade/Tracing - RegistradorTracer, RegistradorTracerOpenTelemetry, RegistradorTracerJaeger, RegistradorTracerDatadog, etc. - abstrair a interface de tracing para permitir troca de backend sem alterar o código de alto nível.
                                separando métricas e logs da lógica do agente.
    '''

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class SolicitacaoLLM:
    prompt: str
    temperatura: float = 0.2
    top_p: float = 0.9
    top_k: int = 40



@dataclass
class RespostaLLM:
    texto: str
    provedor: str


# 1. Abstração (módulo de alto nível depende daqui, não de SDKs concretos)
class ProvedorLLM(ABC):
    @abstractmethod
    def gerar_resposta(self, solicitacao: SolicitacaoLLM) -> RespostaLLM:
        raise NotImplementedError


# 2. Implementações concretas de baixo nível
class ProvedorOpenAI(ProvedorLLM):
    def __init__(self, modelo: str = "gpt-4o-mini"):
        self.modelo = modelo

    def gerar_resposta(self, solicitacao: SolicitacaoLLM) -> RespostaLLM:
        # Aqui entraria a chamada ao SDK/API da OpenAI
        return RespostaLLM(
            texto=f"[{self.modelo} | temp={solicitacao.temperatura}] Resposta simulada para: {solicitacao.prompt}",
            provedor="openai",
        )


class ProvedorOllamaLocal(ProvedorLLM):
    def __init__(self, modelo: str = "gemma4:e4b", host: str = "http://localhost:11434"):
        self.modelo = modelo
        self.host = host

    def gerar_resposta(self, solicitacao: SolicitacaoLLM) -> RespostaLLM:
        # Aqui entraria a chamada HTTP/SDK para o Ollama local
        return RespostaLLM(
            texto=f"[{self.modelo} @ {self.host}] Resposta local simulada para: {solicitacao.prompt}",
            provedor="ollama",
        )


class ProvedorAnthropic(ProvedorLLM):
    def __init__(self, modelo: str = "claude-3-5-sonnet-latest"):
        self.modelo = modelo

    def gerar_resposta(self, solicitacao: SolicitacaoLLM) -> RespostaLLM:
        # Aqui entraria a chamada ao SDK/API da Anthropic
        return RespostaLLM(
            texto=f"[{self.modelo}] Resposta simulada para: {solicitacao.prompt}",
            provedor="anthropic",
        )


# 3. Módulo de alto nível (regra de negócio / orquestração)
class AssistenteTecnico:
    def __init__(self, provedor: ProvedorLLM):
        self.provedor = provedor

    def responder_duvida(self, pergunta: str) -> str:
        solicitacao = SolicitacaoLLM(
            prompt=f"Responda de forma técnica e objetiva: {pergunta}",
            temperatura=0.1,
            top_p=0.9,
            top_k=40
        )
        resposta = self.provedor.gerar_resposta(solicitacao)
        return f"({resposta.provedor}) {resposta.texto}"


# Como usar
pergunta = "Qual a diferença entre RAG e fine-tuning?"

assistente_nuvem = AssistenteTecnico(ProvedorOpenAI())
print(assistente_nuvem.responder_duvida(pergunta))

assistente_local = AssistenteTecnico(ProvedorOllamaLocal())
print(assistente_local.responder_duvida(pergunta))

assistente_claude = AssistenteTecnico(ProvedorAnthropic())
print(assistente_claude.responder_duvida(pergunta))
