"""
FARMTECH SOLUTIONS — FASE 5 / FASE 7
Serviço de Alertas AWS SNS — Mensageria para Funcionários da Fazenda

Integra os dados das Fases 1, 3 e 6 para disparar alertas via:
  - E-mail (AWS SNS → protocolo email)
  - SMS   (AWS SNS → protocolo sms)

Configuração necessária (.env ou variáveis de ambiente):
  AWS_ACCESS_KEY_ID
  AWS_SECRET_ACCESS_KEY
  AWS_REGION            (ex: us-east-1)
  SNS_TOPIC_ARN         (ARN do tópico criado no console AWS)
  ALERTA_EMAIL          (endereço para subscrição)
  ALERTA_PHONE          (telefone no formato +55119XXXXXXXX)

Modo SIMULADO ativo quando AWS_REGION não está configurado.
"""

import os
import json
from datetime import datetime
from typing import Optional

# ─────────────────────────────────────────────────────────
#  CONFIGURAÇÃO
# ─────────────────────────────────────────────────────────
AWS_REGION    = os.environ.get("AWS_REGION",    "us-east-1")
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN", "")
MODO_SIMULADO = not bool(SNS_TOPIC_ARN)

# ─────────────────────────────────────────────────────────
#  TENTATIVA DE IMPORTAÇÃO DO BOTO3
# ─────────────────────────────────────────────────────────
try:
    import boto3
    BOTO3_DISPONIVEL = True
except ImportError:
    BOTO3_DISPONIVEL = False


def _get_sns_client():
    """Retorna o cliente SNS boto3 se configurado."""
    if not BOTO3_DISPONIVEL:
        raise RuntimeError("boto3 não instalado. Execute: pip install boto3")
    return boto3.client(
        "sns",
        region_name=AWS_REGION,
        aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY"),
    )


# ─────────────────────────────────────────────────────────
#  TEMPLATES DE MENSAGEM
# ─────────────────────────────────────────────────────────

def _formatar_alerta_umidade(umidade: float, irrigacao_l: float, talhao: str) -> str:
    return (
        f"🚨 ALERTA FARMTECH — UMIDADE CRÍTICA\n"
        f"Talhão: {talhao}\n"
        f"Umidade atual: {umidade}% (mínimo: 60%)\n"
        f"Ação: Ativar bomba de irrigação. Volume recomendado: {irrigacao_l:.1f} L/m²\n"
        f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
        f"— FarmTech Solutions IoT"
    )


def _formatar_alerta_ph(ph: float, talhao: str) -> str:
    correcao = "calcário dolomítico (pH ácido)" if ph < 5.5 else "enxofre elementar (pH alcalino)"
    return (
        f"⚠️ ALERTA FARMTECH — pH FORA DO IDEAL\n"
        f"Talhão: {talhao}\n"
        f"pH atual: {ph} (ideal: 5.5–6.8)\n"
        f"Ação: Aplicar {correcao}. Consultar agrônomo.\n"
        f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
        f"— FarmTech Solutions IoT"
    )


def _formatar_alerta_npk(nutrientes_deficientes: list, talhao: str) -> str:
    mapa = {
        "N": "ureia (45% N) — 200 kg/ha",
        "P": "superfosfato simples — 150 kg/ha",
        "K": "cloreto de potássio — 100 kg/ha",
    }
    acoes = "\n".join(
        f"  • {n}: aplicar {mapa.get(n, 'consultar engenheiro agrônomo')}"
        for n in nutrientes_deficientes
    )
    return (
        f"⚠️ ALERTA FARMTECH — DEFICIÊNCIA NUTRICIONAL (NPK)\n"
        f"Talhão: {talhao}\n"
        f"Nutrientes deficientes: {', '.join(nutrientes_deficientes)}\n"
        f"Ações corretivas:\n{acoes}\n"
        f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
        f"— FarmTech Solutions IoT"
    )


def _formatar_alerta_visao(classe: str, confianca: float,
                            acao: str, talhao: str) -> str:
    return (
        f"🌿 ALERTA FARMTECH — VISÃO COMPUTACIONAL\n"
        f"Talhão: {talhao}\n"
        f"Diagnóstico: {classe} (confiança: {confianca*100:.1f}%)\n"
        f"Ação recomendada: {acao}\n"
        f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
        f"— FarmTech Solutions IA"
    )


# ─────────────────────────────────────────────────────────
#  FUNÇÃO PRINCIPAL DE ENVIO
# ─────────────────────────────────────────────────────────

def enviar_alerta_sns(
    tipo: str,
    mensagem: str,
    assunto: str = "Alerta FarmTech Solutions",
    topic_arn: Optional[str] = None,
) -> dict:
    """
    Publica uma mensagem no tópico SNS configurado.
    Em modo simulado, apenas imprime e retorna o payload.
    """
    arn = topic_arn or SNS_TOPIC_ARN

    payload = {
        "tipo":       tipo,
        "assunto":    assunto,
        "mensagem":   mensagem,
        "timestamp":  datetime.now().isoformat(),
        "topic_arn":  arn,
    }

    if MODO_SIMULADO or not arn:
        print(f"\n{'─'*55}")
        print(f"📧 [MODO SIMULADO] SNS — {assunto}")
        print(mensagem)
        print(f"{'─'*55}")
        payload["status"] = "SIMULADO"
        return payload

    try:
        client = _get_sns_client()
        response = client.publish(
            TopicArn=arn,
            Subject=assunto,
            Message=mensagem,
        )
        payload["status"]     = "ENVIADO"
        payload["message_id"] = response.get("MessageId", "")
        print(f"✅ Alerta SNS enviado! MessageId={payload['message_id']}")
    except Exception as e:
        payload["status"] = f"ERRO: {e}"
        print(f"❌ Falha ao enviar SNS: {e}")

    return payload


# ─────────────────────────────────────────────────────────
#  HELPERS POR TIPO DE ALERTA
# ─────────────────────────────────────────────────────────

def alerta_umidade(umidade: float, irrigacao_l: float, talhao: str = "Talhão Norte") -> dict:
    msg = _formatar_alerta_umidade(umidade, irrigacao_l, talhao)
    return enviar_alerta_sns("UMIDADE_BAIXA", msg, "⚠️ FarmTech: Umidade Crítica")


def alerta_ph(ph: float, talhao: str = "Talhão Norte") -> dict:
    msg = _formatar_alerta_ph(ph, talhao)
    return enviar_alerta_sns("PH_FORA_DO_IDEAL", msg, "⚠️ FarmTech: pH Anormal")


def alerta_npk(deficientes: list, talhao: str = "Talhão Norte") -> dict:
    msg = _formatar_alerta_npk(deficientes, talhao)
    return enviar_alerta_sns("DEFICIENCIA_NPK", msg, "⚠️ FarmTech: Deficiência Nutricional")


def alerta_visao_computacional(
    classe: str, confianca: float, acao: str,
    talhao: str = "Talhão Norte",
) -> dict:
    msg = _formatar_alerta_visao(classe, confianca, acao, talhao)
    return enviar_alerta_sns("VISAO_COMPUTACIONAL", msg, f"🌿 FarmTech: {classe} Detectado")


def verificar_e_alertar_leitura(leitura: dict, talhao: str = "Talhão Norte") -> list:
    """
    Recebe uma leitura do sensor (Fase 3) e dispara todos os alertas pertinentes.
    Retorna lista de payloads enviados.
    """
    enviados = []

    umidade = leitura.get("UMIDADE_SOLO", 100)
    ph      = leitura.get("PH_CALCULADO", 6.0)
    n       = leitura.get("DEFICIENTE_N", 0)
    p       = leitura.get("DEFICIENTE_P", 0)
    k       = leitura.get("DEFICIENTE_K", 0)

    if umidade < 60.0:
        volume_est = max(0.0, (60.0 - umidade) * 1.5)
        enviados.append(alerta_umidade(umidade, volume_est, talhao))

    if not (5.5 <= ph <= 6.8):
        enviados.append(alerta_ph(ph, talhao))

    deficientes = []
    if n == 1: deficientes.append("N")
    if p == 1: deficientes.append("P")
    if k == 1: deficientes.append("K")
    if deficientes:
        enviados.append(alerta_npk(deficientes, talhao))

    return enviados


# ─────────────────────────────────────────────────────────
#  EXECUÇÃO STANDALONE
# ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 Iniciando Fase 5 — Serviço de Alertas AWS SNS...")
    print(f"   Modo: {'SIMULADO (sem SNS_TOPIC_ARN)' if MODO_SIMULADO else 'REAL (AWS SNS)'}\n")

    # Simula uma leitura crítica para testar os alertas
    leitura_critica = {
        "UMIDADE_SOLO": 42.0,
        "PH_CALCULADO": 4.8,
        "DEFICIENTE_N": 1,
        "DEFICIENTE_P": 0,
        "DEFICIENTE_K": 1,
    }
    verificar_e_alertar_leitura(leitura_critica, talhao="Talhão Norte - Tomate")

    # Simula alerta de visão computacional
    alerta_visao_computacional(
        classe="PRAGA",
        confianca=0.91,
        acao="Aplicar inseticida seletivo — Imidacloprida 200 mL/ha",
        talhao="Talhão Norte",
    )

    print("\n✅ Fase 5 concluída com sucesso!")
