'''
O ProvedorComFallback também implementa ProvedorLLM e recebe dois objetos ProvedorLLM no construtor (principal e secundario). Quem usa o fallback continua falando apenas com a abstração ProvedorLLM, 
sem saber se a resposta veio da API principal ou do plano de contingência.

Attention points:
    Este exemplo é didático e não cobre todos os casos de uso. Em produção, você pode querer:
    - Configurar o fallback para ser acionado apenas em casos de falha de rede,
    - Cuidados com erros não recuperáveis: Em produção, costuma fazer sentido filtrar exceções de rede, timeout ou RateLimitError (429) e não mascarar erros de autenticação (AuthenticationError / 401) ou prompt inválido sem registrar bem.
    - Diferença de latência: Se o fallback(procedor secundario) for muito mais lento que a API principal, pode ser interessante retornar uma mensagem de aviso ao usuário ou registrar métricas de latência. 
                             ou, se for um modelo local, menor, ajustar prompt ou timeout na camada de orquestração para evitar truncamento de resposta.
    - Separar em módulos core, provedores e main/app, para facilitar manutenção e testes unitários.
    - criar testes unitarios para fallback com pytest, criando um ProvedorFake em memória sem chamar API real, para testar AssistenteTecnico sem depender de chamadas externas.
    - Estender fallback para múltiplos provedores, com prioridade e métricas de latência, para escolher o melhor provedor disponível.
    - Chain, como o provedorcomfallback é também um provedorllm, ele pode ser encadeado (fallback1 -> fallback2 -> fallback3) para criar uma cadeia de fallback,
      onde cada provedor é testado em ordem até que um deles retorne uma resposta válida. Ou, injetado em serviços de orquestração de agentes, como LangChain, langraph, sem alterar o código consumidor de alto nível.

      '''


import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


@dataclass
class SolicitacaoLLM:
    prompt: str
    temperatura: float = 0.2


@dataclass
class RespostaLLM:
    texto: str
    provedor: str


class ProvedorLLM(ABC):
    @abstractmethod
    def gerar_resposta(self, solicitacao: SolicitacaoLLM) -> RespostaLLM:
        raise NotImplementedError


class ProvedorAPIPrincipal(ProvedorLLM):
    def __init__(self, modelo: str = "gpt-4o-mini", simular_falha: bool = True):
        self.modelo = modelo
        self.simular_falha = simular_falha

    def gerar_resposta(self, solicitacao: SolicitacaoLLM) -> RespostaLLM:
        if self.simular_falha:
            raise TimeoutError(f"Timeout ou erro HTTP na API principal ({self.modelo})")
        return RespostaLLM(
            texto=f"[{self.modelo}] Resposta da API principal para: {solicitacao.prompt}",
            provedor="api_principal",
        )


class ProvedorOllamaLocal(ProvedorLLM):
    def __init__(self, modelo: str = "gemma4:e4b", host: str = "http://localhost:11434"):
        self.modelo = modelo
        self.host = host

    def gerar_resposta(self, solicitacao: SolicitacaoLLM) -> RespostaLLM:
        return RespostaLLM(
            texto=f"[{self.modelo} @ {self.host}] Resposta local de contingência para: {solicitacao.prompt}",
            provedor="ollama_local",
        )


class ProvedorComFallback(ProvedorLLM):
    def __init__(
        self,
        principal: ProvedorLLM,
        secundario: ProvedorLLM,
        excecoes_capturadas: tuple[type[Exception], ...] = (Exception,),
    ):
        self.principal = principal
        self.secundario = secundario
        self.excecoes_capturadas = excecoes_capturadas

    def gerar_resposta(self, solicitacao: SolicitacaoLLM) -> RespostaLLM:
        try:
            return self.principal.gerar_resposta(solicitacao)
        except self.excecoes_capturadas as exc:
            logger.warning(
                "Falha no provedor principal (%s). Acionando fallback. Motivo: %s",
                type(self.principal).__name__,
                exc,
            )
            return self.secundario.gerar_resposta(solicitacao)


class AssistenteTecnico:
    def __init__(self, provedor: ProvedorLLM):
        self.provedor = provedor

    def responder_duvida(self, pergunta: str) -> str:
        solicitacao = SolicitacaoLLM(
            prompt=f"Responda de forma técnica e objetiva: {pergunta}",
            temperatura=0.1,
        )
        resposta = self.provedor.gerar_resposta(solicitacao)
        return f"({resposta.provedor}) {resposta.texto}"


if __name__ == "__main__":
    provedor_resiliente = ProvedorComFallback(
        principal=ProvedorAPIPrincipal(simular_falha=True),
        secundario=ProvedorOllamaLocal(modelo="gemma4:e4b"),
    )
    assistente = AssistenteTecnico(provedor_resiliente)
    print(assistente.responder_duvida("Quando usar fallback local em LLMs?"))
