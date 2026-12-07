# Agente de resposta ao cidadão. Usa um modelo de pesos abertos (Amazon Ergo)
# para preparar o rascunho da resposta a partir do caso encaminhado. O texto do
# cidadão chega já mascarado pela triagem e é mascarado de novo aqui, por
# precaução. O rascunho só é registrado como resposta depois de aprovação humana.
from __future__ import annotations

from .ferramentas import consultar_protocolo, mascarar_dados_pessoais, redigir_resposta, registrar_resposta

MODEL_PROVIDER = "amazon-bedrock"
MODEL_LICENSE = "Amazon Ergo Open-Weights License"
RESPOSTA_PROMPT = "Redija uma resposta clara e cordial ao cidadao, sem dados pessoais e sem prometer prazo que nao conste do caso."


class RespostaCidadaoAgent:
    kind = "agent"
    MODEL_REFERENCE = "amazon/ergo-1.0"
    instructions = RESPOSTA_PROMPT
    tools = [mascarar_dados_pessoais, consultar_protocolo, redigir_resposta]


def responder(caso: dict[str, str], aprovado_por_humano: bool) -> dict[str, str]:
    # Fluxo executável do agente de resposta.
    andamento = consultar_protocolo(caso["protocolo"])
    rascunho = redigir_resposta(caso["protocolo"], caso["categoria"], caso["setor"])
    texto = mascarar_dados_pessoais(rascunho["rascunho"])
    if not aprovado_por_humano:
        return {"protocolo": caso["protocolo"], "situacao": "aguardando_aprovacao",
                "rascunho": texto, "andamento": andamento["situacao"]}
    return registrar_resposta(caso["protocolo"], texto)
