'''
Exemplo de implementação do padrão ISP (Interface Segregation Principle) aplicado a um sistema de RAG (Retrieval-Augmented Generation) em Python.
O serviço de RAG é composto por três responsabilidades segregadas:
segregar por responsabilidade: 
    recuperar contexto, gerar resposta e registrar/avaliar resposta (ou guardar em cache). 

Assim, um retriever simples não precisa saber nada de geração, e um gerador não precisa saber de onde vieram os chunks.


Troca independente de peças: Você pode plugar um retriever híbrido (BM25 + vetor) em RecuperadorContextoBase sem alterar GeradorLLMBase nem ServicoConsultaRAG.
Auditoria e observabilidade opcionais: registrador é opcional; se em ambiente de teste você não quer logar nada, não precisa criar um logger falso.
Evita "god interfaces": Um componente que só formata prompt ou só grava trilha de auditoria não é forçado a implementar buscar().


O que da pra fazer a mais:
- Adicionar cache semãntico ou de respostas para perguntas frequentes.
- Implementar fallback para outro modelo de LLM caso o principal falhe ou esteja indisponível.
- Suporte a múltiplos retrievers e agregação de resultados (ex.: BM25 + embeddings).
- Adicionar métricas de qualidade da resposta, como BLEU, ROUGE ou similar,
- Adicionar suporte a streaming de respostas para LLMs que suportam isso, permitindo que o usuário veja a resposta sendo construída em tempo real.
- Adicionar etapa de reranking com ISP ou filtragem de documentos antes da geração da resposta, para melhorar a relevância do contexto fornecido ao modelo.
'''

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Documento:
    id: str
    conteudo: str
    fonte: str
    score: float = 0.0


@dataclass
class ConsultaRAG:
    pergunta: str
    top_k: int = 3
    exigir_citacao: bool = True
    metadados: dict[str, str] = field(default_factory=dict)


@dataclass
class RespostaRAG:
    pergunta: str
    resposta: str
    documentos_usados: list[Documento]


# Interfaces segregadas (ISP)
class RecuperadorContextoBase(ABC):
    @abstractmethod
    def buscar(self, consulta: ConsultaRAG) -> list[Documento]:
        pass


class GeradorRespostaBase(ABC):
    @abstractmethod
    def gerar(self, consulta: ConsultaRAG, contexto: list[Documento]) -> str:
        pass


class RegistradorAuditoriaBase(ABC):
    @abstractmethod
    def registrar(self, resposta: RespostaRAG) -> None:
        pass


# Implementações concretas focadas apenas no que fazem
class RecuperadorVetorialSimples(RecuperadorContextoBase):
    def __init__(self, base_conhecimento: list[Documento]) -> None:
        self.base_conhecimento = base_conhecimento

    def buscar(self, consulta: ConsultaRAG) -> list[Documento]:
        # Exemplo didático por sobreposição de palavras-chave (em produção: embeddings + vector store)
        termos = set(consulta.pergunta.lower().split())
        ranqueados: list[Documento] = []

        for doc in self.base_conhecimento:
            palavras_doc = set(doc.conteudo.lower().split())
            acertos = len(termos & palavras_doc)
            if acertos > 0:
                ranqueados.append(
                    Documento(
                        id=doc.id,
                        conteudo=doc.conteudo,
                        fonte=doc.fonte,
                        score=float(acertos),
                    )
                )

        ranqueados.sort(key=lambda d: d.score, reverse=True)
        return ranqueados[: consulta.top_k]


class GeradorLLMBase(GeradorRespostaBase):
    def __init__(self, modelo: str = "gemma4:e4b") -> None:
        self.modelo = modelo

    def gerar(self, consulta: ConsultaRAG, contexto: list[Documento]) -> str:
        if not contexto:
            return "Não encontrei base suficiente nos documentos para responder com segurança."

        fontes = ", ".join(sorted({doc.fonte for doc in contexto}))
        trechos = " | ".join(doc.conteudo for doc in contexto)
        citacao = f" [Fontes: {fontes}]" if consulta.exigir_citacao else ""
        return f"[{self.modelo}] Baseado em ({trechos}), resposta para '{consulta.pergunta}'{citacao}."


class RegistradorConsole(RegistradorAuditoriaBase):
    def registrar(self, resposta: RespostaRAG) -> None:
        ids_docs = [d.id for d in resposta.documentos_usados]
        print(
            f"[AUDITORIA] Pergunta='{resposta.pergunta}' | "
            f"Docs={ids_docs} | Resposta='{resposta.resposta}'"
        )


# Serviço de aplicação que coordena as etapas sem inflar contratos
class ServicoConsultaRAG:
    def __init__(
        self,
        recuperador: RecuperadorContextoBase,
        gerador: GeradorRespostaBase,
        registrador: RegistradorAuditoriaBase | None = None,
    ) -> None:
        self.recuperador = recuperador
        self.gerador = gerador
        self.registrador = registrador

    def responder(self, consulta: ConsultaRAG) -> RespostaRAG:
        documentos = self.recuperador.buscar(consulta)
        texto_resposta = self.gerador.gerar(consulta, documentos)
        resultado = RespostaRAG(
            pergunta=consulta.pergunta,
            resposta=texto_resposta,
            documentos_usados=documentos,
        )

        if isinstance(self.registrador, RegistradorAuditoriaBase):
            self.registrador.registrar(resultado)

        return resultado


# Uso
docs = [
    Documento("DOC-1", "Política de reembolso permite solicitação em até 7 dias corridos.", "politica_vendas.pdf"),
    Documento("DOC-2", "Pagamentos via PIX compensam em segundos; boleto leva até 2 dias úteis.", "pagamentos.md"),
    Documento("DOC-3", "Limites de crédito são revisados mensalmente conforme histórico de faturas.", "credito.txt"),
]

servico_rag = ServicoConsultaRAG(
    recuperador=RecuperadorVetorialSimples(docs),
    gerador=GeradorLLMBase(modelo="gemma4:e4b"),
    registrador=RegistradorConsole(),
)

consulta = ConsultaRAG(
    pergunta="Como funciona reembolso e pagamento via PIX?",
    top_k=2,
    exigir_citacao=True,
    metadados={"canal": "atendimento"},
)

resposta = servico_rag.responder(consulta)
