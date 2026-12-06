'''
    No LSP (Princípio da Substituição de Liskov), diferentes implementações de modelos de embedding vetorial podem ser trocadas livremente na mesma função de busca desde que cumpram o mesmo contrato: receber um texto e devolver um vetor numérico (list[float]) com a mesma dimensionalidade esperada pelo índice ou pela métrica de similaridade usada na busca.
'''

from abc import ABC, abstractmethod
import math


class ProvedorEmbedding(ABC):
    """Contrato base: todo provedor gera um vetor de tamanho fixo (`dimensao`)."""

    @property
    @abstractmethod
    def dimensao(self) -> int:
        pass

    @abstractmethod
    def gerar_embedding(self, texto: str) -> list[float]:
        pass


def _normalizar_l2(vetor: list[float]) -> list[float]:
    norma = math.sqrt(sum(valor * valor for valor in vetor))
    if norma == 0.0:
        return [0.0 for _ in vetor]
    return [valor / norma for valor in vetor]


class EmbeddingLexicoLeve(ProvedorEmbedding):
    """Modelo leve baseado em contagem de palavras-chave mapeadas para 3 dimensões."""

    @property
    def dimensao(self) -> int:
        return 3

    def gerar_embedding(self, texto: str) -> list[float]:
        if not texto or not texto.strip():
            raise ValueError("O texto para embedding não pode ser vazio.")
        t = texto.lower()
        vetor = [
            float(t.count("busca") + t.count("vetor")),
            float(t.count("modelo") + t.count("embedding")),
            float(t.count("banco") + t.count("indice")),
        ]
        return _normalizar_l2(vetor)


class EmbeddingSemanticoDense(ProvedorEmbedding):
    """Modelo denso simulado que também entrega vetores normalizados de dimensão 3."""

    @property
    def dimensao(self) -> int:
        return 3

    def gerar_embedding(self, texto: str) -> list[float]:
        if not texto or not texto.strip():
            raise ValueError("O texto para embedding não pode ser vazio.")
        t = texto.lower()
        vetor = [
            0.8 if "semantica" in t or "similaridade" in t or "busca" in t else 0.1,
            0.7 if "rede" in t or "neural" in t or "modelo" in t else 0.2,
            0.9 if "rag" in t or "documento" in t or "indice" in t else 0.15,
        ]
        return _normalizar_l2(vetor)


def _similaridade_cosseno(v1: list[float], v2: list[float]) -> float:
    return sum(a * b for a, b in zip(v1, v2))


def buscar_documentos_similares(
    consulta: str,
    documentos: list[str],
    provedor: ProvedorEmbedding,
    top_k: int = 2,
) -> list[tuple[str, float]]:
    """
    Função de busca única que aceita qualquer ProvedorEmbedding compatível com o LSP.
    """
    if top_k <= 0:
        raise ValueError("top_k deve ser maior que zero.")

    emb_consulta = provedor.gerar_embedding(consulta)
    if len(emb_consulta) != provedor.dimensao:
        raise ValueError("Dimensão do embedding diverge da dimensão declarada.")

    resultados: list[tuple[str, float]] = []
    for doc in documentos:
        emb_doc = provedor.gerar_embedding(doc)
        if len(emb_doc) != provedor.dimensao:
            raise ValueError("Documento gerou embedding com dimensão incompatível.")
        score = _similaridade_cosseno(emb_consulta, emb_doc)
        resultados.append((doc, score))

    resultados.sort(key=lambda item: item[1], reverse=True)
    return resultados[:top_k]


# Uso com diferentes provedores na mesma função de busca
base_conhecimento = [
    "Como funciona a busca vetorial e o índice em bancos de dados.",
    "Ajustando hiperparâmetros de um modelo neural para embedding semântico.",
    "Receita de pão caseiro com fermentação natural.",
]

consulta = "busca semântica em modelo de embedding"

for provedor in (EmbeddingLexicoLeve(), EmbeddingSemanticoDense()):
    top_docs = buscar_documentos_similares(consulta, base_conhecimento, provedor, top_k=2)
    print(f"Provedor: {provedor.__class__.__name__}")
    for doc, score in top_docs:
        print(f"  score={score:.4f} | {doc}")
