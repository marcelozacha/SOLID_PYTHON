'''
Exemplo de aplicação do Princípio de Substituição de Liskov (LSP) em Python.
Qualquer implementação de gerador de texto ou modelo deve cumprir o mesmo contrato de entrada, saída e comportamento esperado pelo código que o consome

GeradorRespostaIA define o contrato (gerar_resposta). Tanto ModeloRapidoIA quanto ModeloRaciocinioIA podem ser passados para responder_pergunta sem quebrar a chamada ou exigir tratamento especial por subtipo

Por que esse exemplo respeita o LSP
Mesma pré-condição: Ambas as classes exigem um prompt válido (não vazio) e não impõem restrições extras que a classe base não exija.
Mesma pós-condição: Ambas retornam uma str coerente com o prompt recebido.
Substituição transparente: responder_pergunta funciona com ModeloRapidoIA ou ModeloRaciocinioIA sem isinstance ou if/elif por tipo de modelo.


Se uma terceira classe ModeloSomenteImagemIA(GeradorRespostaIA) levantasse NotImplementedError em gerar_resposta(prompt) ou retornasse None quando o chamador espera texto, ela violaria o LSP—mesmo herdando de GeradorRespostaIA. Nesse caso, o correto seria criar uma abstração separada (como GeradorImagemIA) em vez de forçar a herança.
'''

from abc import ABC, abstractmethod


class GeradorRespostaIA(ABC):
    """Contrato base: toda implementação deve retornar uma string não vazia."""

    @abstractmethod
    def gerar_resposta(self, prompt: str) -> str:
        pass


class ModeloRapidoIA(GeradorRespostaIA):
    """Subclasse focada em respostas diretas e de baixa latência."""

    def gerar_resposta(self, prompt: str) -> str:
        if not prompt.strip():
            raise ValueError("O prompt não pode ser vazio.")
        return f"[Resposta rápida] Resposta objetiva para: {prompt.strip()}"


class ModeloRaciocinioIA(GeradorRespostaIA):
    """Subclasse focada em análise mais detalhada, mantendo o mesmo contrato."""

    def gerar_resposta(self, prompt: str) -> str:
        if not prompt.strip():
            raise ValueError("O prompt não pode ser vazio.")
        return (
            f"[Análise detalhada] Pontos principais avaliados para: {prompt.strip()}. "
            "Conclusão estruturada pronta para uso."
        )


def responder_pergunta(gerador: GeradorRespostaIA, pergunta: str) -> str:
    """
    Função cliente que depende apenas de GeradorRespostaIA.
    Qualquer subclasse válida pode substituir outra sem alterar o fluxo.
    """
    resposta = gerador.gerar_resposta(pergunta)
    if not isinstance(resposta, str):
        raise TypeError("Contrato violado: a resposta deve ser str.")
    return resposta


# Uso substituível (LSP)
pergunta = "Como reduzir latência em pipelines com LLMs?"

print(responder_pergunta(ModeloRapidoIA(), pergunta))
print(responder_pergunta(ModeloRaciocinioIA(), pergunta))
