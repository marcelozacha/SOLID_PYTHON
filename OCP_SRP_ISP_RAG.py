'''

Pipeline RAG integrando SRP, OCP e ISP com ABC e dataclasses em Python.
Exemplo de aplicação do Princípio da Responsabilidade Única (SRP), Princípio Aberto/Fechado (OCP) e Princípio da Segregação de Interfaces (ISP) em um pipeline RAG (Retrieval-Augmented Generation).

SRP, OCP e ISP trabalham juntos em um pipeline RAG, cada princípio resolve um problema diferente de manutenção e acoplamento:
SRP (Single Responsibility Principle): Cada etapa tem uma responsabilidade clara (ler/fatiar na ingestão, buscar contexto na recuperação, gerar resposta na geração e orquestrar no serviço), evitando classes "faz-tudo".
OCP (Open/Closed Principle): Novas fontes, estratégias de chunking, buscadores ou geradores entram criando novas classes e registrando/injetando no fluxo, sem alterar o código principal do pipeline.
ISP (Interface Segregation Principle): Contratos pequenos e específicos por capacidade, para nenhum componente implementar métodos que não usa (ex.: um registrador de métricas não precisa implementar buscar()).


Princípio	Papel no pipeline RAG	Exemplo neste código
SRP	Separa ingestão de consulta e isola cada etapa em um motivo de mudança.	PipelineIngestaoRAG só ingere; PipelineConsultaRAG só busca, gera e registra.
OCP	Permite adicionar novos formatos, chunkers, buscadores ou geradores sem reescrever o fluxo.	Adicionar LeitorJSON ou BuscadorVetorial sem alterar PipelineIngestaoRAG ou PipelineConsultaRAG.
ISP	Mantém contratos pequenos e específicos por função.	RegistradorUsoBase só exige registrar(), sem obrigar a implementar ler(), fatiar() ou buscar().
'''

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass(frozen=True)
class DocumentoBruto:
    origem: str
    formato: str
    conteudo: str


@dataclass(frozen=True)
class Chunk:
    id: str
    texto: str
    origem: str


@dataclass(frozen=True)
class RespostaRAG:
    pergunta: str
    resposta: str
    fontes: list[str]
    metadados: dict[str, str] = field(default_factory=dict)


# --- ISP: Contratos pequenos e focados em cada capacidade ---
class LeitorFonteBase(ABC):
    @abstractmethod
    def ler(self, documento: DocumentoBruto) -> str:
        pass


class ChunkerBase(ABC):
    @abstractmethod
    def fatiar(self, texto: str, origem: str) -> list[Chunk]:
        pass


class BuscadorBase(ABC):
    @abstractmethod
    def buscar(self, pergunta: str, chunks: list[Chunk], top_k: int = 2) -> list[Chunk]:
        pass


class GeradorBase(ABC):
    @abstractmethod
    def gerar(self, pergunta: str, contexto: list[Chunk]) -> str:
        pass


class RegistradorUsoBase(ABC):
    @abstractmethod
    def registrar(self, resposta: RespostaRAG) -> None:
        pass


# --- SRP + OCP: Implementações isoladas e extensíveis ---
class LeitorTexto(LeitorFonteBase):
    def ler(self, documento: DocumentoBruto) -> str:
        return documento.conteudo.strip()


class LeitorMarkdown(LeitorFonteBase):
    def ler(self, documento: DocumentoBruto) -> str:
        linhas = [linha.lstrip("#").strip() for linha in documento.conteudo.splitlines() if linha.strip()]
        return " ".join(linhas)


class ChunkerPorSentenca(ChunkerBase):
    def fatiar(self, texto: str, origem: str) -> list[Chunk]:
        partes = [parte.strip() for parte in texto.split(".") if parte.strip()]
        return [
            Chunk(id=f"{origem}#{i}", texto=f"{parte}.", origem=origem)
            for i, parte in enumerate(partes, start=1)
        ]


class BuscadorPalavrasChave(BuscadorBase):
    def buscar(self, pergunta: str, chunks: list[Chunk], top_k: int = 2) -> list[Chunk]:
        termos = {p.lower().strip("?.,!") for p in pergunta.split() if len(p) > 2}
        pontuados = []
        for chunk in chunks:
            score = sum(1 for t in termos if t in chunk.texto.lower())
            if score > 0:
                pontuados.append((score, chunk))
        pontuados.sort(key=lambda item: item[0], reverse=True)
        return [chunk for _, chunk in pontuados[:top_k]]


class GeradorEstruturado(GeradorBase):
    def gerar(self, pergunta: str, contexto: list[Chunk]) -> str:
        if not contexto:
            return "Contexto insuficiente para responder com segurança."
        trechos = " | ".join(c.texto for c in contexto)
        return f"Com base no contexto ({trechos}), resposta para '{pergunta}'."


class RegistradorConsole(RegistradorUsoBase):
    def registrar(self, resposta: RespostaRAG) -> None:
        print(f"[LOG] Pergunta='{resposta.pergunta}' | Fontes={resposta.fontes}")


# --- SRP: Orquestradores separados para ingestão e consulta ---
class PipelineIngestaoRAG:
    def __init__(self, leitores: dict[str, LeitorFonteBase], chunker: ChunkerBase) -> None:
        self.leitores = leitores
        self.chunker = chunker

    def ingerir(self, documentos: list[DocumentoBruto]) -> list[Chunk]:
        base_chunks: list[Chunk] = []
        for doc in documentos:
            leitor = self.leitores.get(doc.formato)
            if leitor is None:
                continue
            texto = leitor.ler(doc)
            base_chunks.extend(self.chunker.fatiar(texto, doc.origem))
        return base_chunks


class PipelineConsultaRAG:
    def __init__(
        self,
        buscador: BuscadorBase,
        gerador: GeradorBase,
        registrador: RegistradorUsoBase | None = None,
    ) -> None:
        self.buscador = buscador
        self.gerador = gerador
        self.registrador = registrador

    def responder(self, pergunta: str, chunks: list[Chunk], top_k: int = 2) -> RespostaRAG:
        contexto = self.buscador.buscar(pergunta, chunks, top_k=top_k)
        texto_resposta = self.gerador.gerar(pergunta, contexto)
        fontes = sorted({c.origem for c in contexto})
        resultado = RespostaRAG(pergunta=pergunta, resposta=texto_resposta, fontes=fontes)

        if isinstance(self.registrador, RegistradorUsoBase):
            self.registrador.registrar(resultado)

        return resultado


# Uso
docs = [
    DocumentoBruto("guia.md", "md", "# SRP e OCP\nSRP separa responsabilidades. OCP permite estender sem alterar."),
    DocumentoBruto("notas.txt", "txt", "ISP evita interfaces grandes. Cada componente depende do que usa."),
]

ingestao = PipelineIngestaoRAG(
    leitores={"md": LeitorMarkdown(), "txt": LeitorTexto()},
    chunker=ChunkerPorSentenca(),
)
chunks_indexados = ingestao.ingerir(docs)

consulta = PipelineConsultaRAG(
    buscador=BuscadorPalavrasChave(),
    gerador=GeradorEstruturado(),
    registrador=RegistradorConsole(),
)
resposta = consulta.responder("Como ISP e OCP ajudam o pipeline?", chunks_indexados)
print(resposta.resposta)
