'''
Exemplo de aplicação do Princípio Aberto/Fechado (OCP) em Python para um sistema de indexação RAG (Retrieval-Augmented Generation).
O OCP (Open/Closed Principle) significa que você pode estender o comportamento do sistema sem modificar o código existente, evitando introduzir bugs em funcionalidades já testadas.

o OCP (Open/Closed Principle) aparece quando o pipeline principal fica fechado para modificação, mas aberto para extensão ao receber novos formatos de documento (ex.: Markdown, CSV, JSON) ou novas estratégias de chunking (ex.: por tamanho fixo, por parágrafo/sentença).
Em vez de encher um extrator ou chunker de if/elif por tipo de arquivo ou modo de corte, você define contratos abstratos com abc.ABC e pluga novas implementações sem tocar no IndexadorRAG.

- Novos formatos de fonte sem if/elif no indexador: Para suportar .json, .csv ou .html, basta criar uma subclasse de LeitorFonteBase e registrá-la no dicionário leitores_por_formato.
- Novos chunkers sem mexer em IndexadorRAG.indexar: Trocar ChunkPorSentenca por ChunkPorTamanhoFixo ou por um chunker semântico exige apenas instanciar outra implementação de EstrategiaChunkingBase.
- Contratos claros com ABC: Toda nova fonte ou chunker é obrigada a implementar ler ou dividir, mantendo o fluxo principal previsível.

'''

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass(frozen=True)
class DocumentoBruto:
    origem: str
    formato: str
    conteudo_bruto: str


@dataclass(frozen=True)
class ChunkRAG:
    id: str
    texto: str
    origem: str
    metadados: dict[str, str] = field(default_factory=dict)


# 1. Aberto para extensão de novos formatos de fonte
class LeitorFonteBase(ABC):
    @abstractmethod
    def ler(self, documento: DocumentoBruto) -> str:
        pass


class LeitorTextoSimples(LeitorFonteBase):
    def ler(self, documento: DocumentoBruto) -> str:
        return documento.conteudo_bruto.strip()


class LeitorMarkdown(LeitorFonteBase):
    def ler(self, documento: DocumentoBruto) -> str:
        linhas_limpas = [
            linha.lstrip("#").strip()
            for linha in documento.conteudo_bruto.splitlines()
            if linha.strip()
        ]
        return " ".join(linhas_limpas)


# Novo formato adicionado SEM alterar LeitorFonteBase nem IndexadorRAG
class LeitorChaveValor(LeitorFonteBase):
    def ler(self, documento: DocumentoBruto) -> str:
        pares = [
            f"{chave.strip()}: {valor.strip()}"
            for linha in documento.conteudo_bruto.splitlines()
            if "=" in linha
            for chave, valor in [linha.split("=", 1)]
        ]
        return "; ".join(pares)


# 2. Aberto para extensão de novas estratégias de chunking
class EstrategiaChunkingBase(ABC):
    @abstractmethod
    def dividir(self, texto: str, origem: str) -> list[ChunkRAG]:
        pass


class ChunkPorTamanhoFixo(EstrategiaChunkingBase):
    def __init__(self, tamanho: int = 70) -> None:
        self.tamanho = tamanho

    def dividir(self, texto: str, origem: str) -> list[ChunkRAG]:
        chunks: list[ChunkRAG] = []
        for idx, inicio in enumerate(range(0, len(texto), self.tamanho), start=1):
            trecho = texto[inicio : inicio + self.tamanho].strip()
            if trecho:
                chunks.append(
                    ChunkRAG(
                        id=f"{origem}#c{idx}",
                        texto=trecho,
                        origem=origem,
                        metadados={"estrategia": "tamanho_fixo"},
                    )
                )
        return chunks


# Nova estratégia de chunking adicionada SEM alterar o fluxo principal
class ChunkPorSentenca(EstrategiaChunkingBase):
    def dividir(self, texto: str, origem: str) -> list[ChunkRAG]:
        sentencas = [s.strip() for s in texto.split(".") if s.strip()]
        return [
            ChunkRAG(
                id=f"{origem}#s{idx}",
                texto=f"{sentenca}.",
                origem=origem,
                metadados={"estrategia": "sentenca"},
            )
            for idx, sentenca in enumerate(sentencas, start=1)
        ]


# 3. Fluxo principal fechado para modificação ao adicionar fontes ou chunkers
class IndexadorRAG:
    def __init__(
        self,
        leitores_por_formato: dict[str, LeitorFonteBase],
        estrategia_chunking: EstrategiaChunkingBase,
    ) -> None:
        self.leitores_por_formato = leitores_por_formato
        self.estrategia_chunking = estrategia_chunking

    def indexar(self, documentos: list[DocumentoBruto]) -> list[ChunkRAG]:
        todos_chunks: list[ChunkRAG] = []

        for doc in documentos:
            leitor = self.leitores_por_formato.get(doc.formato)
            if leitor is None:
                print(f"[AVISO] Formato '{doc.formato}' sem leitor registrado para '{doc.origem}'.")
                continue

            texto_extraido = leitor.ler(doc)
            chunks = self.estrategia_chunking.dividir(texto_extraido, doc.origem)
            todos_chunks.extend(chunks)

        return todos_chunks


# Uso
documentos = [
    DocumentoBruto("guia_api.md", "md", "# Autenticação\nUse token Bearer no header."),
    DocumentoBruto("config.env", "kv", "modelo=gemma4:e4b\ntop_k=4\nchunk_overlap=50"),
    DocumentoBruto("notas.txt", "txt", "RAG reduz alucinação ao grounding. Chunking melhora recuperação."),
]

leitores = {
    "md": LeitorMarkdown(),
    "kv": LeitorChaveValor(),
    "txt": LeitorTextoSimples(),
}

indexador = IndexadorRAG(
    leitores_por_formato=leitores,
    estrategia_chunking=ChunkPorSentenca(),
)

chunks_gerados = indexador.indexar(documentos)
for chunk in chunks_gerados:
    print(chunk)
