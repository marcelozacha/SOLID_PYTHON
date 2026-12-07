'''
    Exemplo de aplicação do SRP em um sistema de RAG (Retrieval-Augmented Generation)

    No contexto de RAG, o SRP (Single Responsibility Principle) significa dar a cada componente uma única responsabilidade clara, para que você possa alterar como o texto é cortado, 
    como o vetor é buscado ou como o modelo responde sem quebrar o restante do fluxo.

    Em vez de colocar tudo numa função gigante ou numa única classe PipelineRAG, dividimos o fluxo em quatro peças simples: cortar texto, buscar trechos, gerar resposta e orquestrar.


    FatiadorPorTamanho: Só muda se você quiser trocar o critério de corte (ex.: overlap, sentenças ou tokens).
    BuscadorPalavrasChave: Só muda se você quiser trocar a busca (ex.: embeddings, FAISS ou busca híbrida).
    GeradorSimples: Só muda se você quiser trocar o modelo ou o formato da resposta.
    AssistenteRAG: Só muda se a sequência ou o fluxo geral do caso de uso mudar.
'''
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Trecho:
    id: str
    texto: str
    fonte: str


# 1. Responsabilidade: apenas fatiar o texto em pedaços menores
class FatiadorTextoBase(ABC):
    @abstractmethod
    def fatiar(self, texto: str, fonte: str, tamanho: int = 80) -> list[Trecho]:
        pass


class FatiadorPorTamanho(FatiadorTextoBase):
    def fatiar(self, texto: str, fonte: str, tamanho: int = 80) -> list[Trecho]:
        partes = [texto[i : i + tamanho].strip() for i in range(0, len(texto), tamanho)]
        return [
            Trecho(id=f"{fonte}-{idx + 1}", texto=parte, fonte=fonte)
            for idx, parte in enumerate(partes)
            if parte
        ]


# 2. Responsabilidade: apenas buscar trechos relevantes para a pergunta
class BuscadorContextoBase(ABC):
    @abstractmethod
    def buscar(self, pergunta: str, trechos: list[Trecho]) -> list[Trecho]:
        pass


class BuscadorPalavrasChave(BuscadorContextoBase):
    def buscar(self, pergunta: str, trechos: list[Trecho]) -> list[Trecho]:
        palavras = {p.lower().strip("?.,!") for p in pergunta.split()}
        encontrados = [
            t for t in trechos if any(p in t.texto.lower() for p in palavras if len(p) > 2)
        ]
        return encontrados or trechos[:1]


# 3. Responsabilidade: apenas montar a resposta a partir do contexto recebido
class GeradorRespostaBase(ABC):
    @abstractmethod
    def gerar(self, pergunta: str, contexto: list[Trecho]) -> str:
        pass


class GeradorSimples(GeradorRespostaBase):
    def gerar(self, pergunta: str, contexto: list[Trecho]) -> str:
        base = " | ".join(t.texto for t in contexto)
        return f"Pergunta: {pergunta}\nResposta baseada no contexto ({base})"


# 4. Responsabilidade: apenas coordenar a ordem das etapas
class AssistenteRAG:
    def __init__(
        self,
        fatiador: FatiadorTextoBase,
        buscador: BuscadorContextoBase,
        gerador: GeradorRespostaBase,
    ) -> None:
        self.fatiador = fatiador
        self.buscador = buscador
        self.gerador = gerador

    def perguntar(self, texto_base: str, fonte: str, pergunta: str) -> str:
        trechos = self.fatiador.fatiar(texto_base, fonte)
        contexto = self.buscador.buscar(pergunta, trechos)
        return self.gerador.gerar(pergunta, contexto)


# Uso
documento = (
    "O SRP divide um sistema em partes coesas. "
    "No RAG, separar recuperação e geração facilita testes e manutenção."
)

assistente = AssistenteRAG(
    fatiador=FatiadorPorTamanho(),
    buscador=BuscadorPalavrasChave(),
    gerador=GeradorSimples(),
)

print(assistente.perguntar(documento, "manual.md", "Como o RAG facilita manutenção?"))
