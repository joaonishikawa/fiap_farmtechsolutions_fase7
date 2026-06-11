"""
FARMTECH SOLUTIONS — FASE 3
Simulador IoT — ESP32 com Sensores de Irrigação Automatizada

Simula em Python o comportamento do circuito Wokwi (ESP32 + DHT22 + LDR + Relé),
com operações CRUD integradas ao banco da Fase 2.

Sensores simulados:
  - DHT22  → Umidade do solo
  - LDR    → pH do solo (mapeamento analógico)
  - Botões → Estado dos nutrientes N, P, K
  - Relé   → Bomba de irrigação
"""

import time
import random
import numpy as np
from datetime import datetime
from typing import Optional

# Importa o banco da Fase 2 (o dashboard centraliza tudo)
try:
    from scripts.fase2_banco_dados import inserir_leitura, registrar_alerta, inicializar_banco
except ImportError:
    from fase2_banco_dados import inserir_leitura, registrar_alerta, inicializar_banco


# ─────────────────────────────────────────────────────────
#  CONSTANTES AGRONÔMICAS (Cultura: Tomate)
# ─────────────────────────────────────────────────────────
UMIDADE_MINIMA       = 60.0   # % — abaixo disso, bomba liga
PH_IDEAL_MIN         = 5.5
PH_IDEAL_MAX         = 6.8

# Influência química dos nutrientes no pH (lógica do main.ino)
IMPACTO_N_NO_PH      = -1.5
IMPACTO_P_NO_PH      = -0.5
IMPACTO_K_NO_PH      = -1.0


class SensorTomateIoT:
    """
    Representa o ESP32 + sensores do circuito Wokwi.
    Mantém estado interno flutuante para simular variação de campo.
    """

    def __init__(self, umidade_inicial: float = 65.0, ph_inicial: float = 6.2):
        self.umidade_atual = umidade_inicial
        self.ph_atual      = ph_inicial
        self._ciclo        = 0

    # ── Sensor DHT22 (Umidade) ──────────────────────────────
    def _ler_dht22(self) -> float:
        delta = np.random.uniform(-1.2, 1.2)
        # Deriva gradual para simular evapotranspiração
        deriva = -0.3 if self.umidade_atual > 40 else 0.4
        self.umidade_atual = float(np.clip(self.umidade_atual + delta + deriva, 25.0, 90.0))
        return round(self.umidade_atual, 2)

    # ── Sensor LDR → pH ────────────────────────────────────
    def _ler_ldr_como_ph(self) -> float:
        delta = np.random.uniform(-0.08, 0.08)
        self.ph_atual = float(np.clip(self.ph_atual + delta, 4.0, 7.5))
        return round(self.ph_atual, 2)

    # ── Lógica de Relé (Bomba) ─────────────────────────────
    @staticmethod
    def _decidir_bomba(umidade: float) -> str:
        return "LIGADA" if umidade < UMIDADE_MINIMA else "DESLIGADA"

    # ── Leitura completa (chamada pelo dashboard e pela Fase 3 standalone) ──
    def ler_sensores_ao_vivo(
        self,
        n_status: int = 0,   # 0=OK, 1=DEFICIENTE
        p_status: int = 0,
        k_status: int = 0,
    ) -> dict:
        """Retorna uma leitura completa simulando o ESP32."""
        self._ciclo += 1

        umidade     = self._ler_dht22()
        ph_base     = self._ler_ldr_como_ph()

        # Aplica impacto dos nutrientes no pH (igual ao main.ino)
        ph_ajustado = ph_base
        if n_status == 1: ph_ajustado += IMPACTO_N_NO_PH
        if p_status == 1: ph_ajustado += IMPACTO_P_NO_PH
        if k_status == 1: ph_ajustado += IMPACTO_K_NO_PH
        ph_ajustado = round(float(np.clip(ph_ajustado, 3.0, 7.5)), 2)

        status_bomba = self._decidir_bomba(umidade)

        # Verifica se precisa de fertirrigação
        fertirrigacao = (
            status_bomba == "LIGADA"
            and not (PH_IDEAL_MIN <= ph_ajustado <= PH_IDEAL_MAX)
        )

        return {
            "ciclo":              self._ciclo,
            "UMIDADE_SOLO":       umidade,
            "PH_CALCULADO":       ph_ajustado,
            "DEFICIENTE_N":       n_status,
            "DEFICIENTE_P":       p_status,
            "DEFICIENTE_K":       k_status,
            "STATUS_BOMBA":       status_bomba,
            "FERTIRRIGACAO":      fertirrigacao,
            "timestamp":          datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }


# ─────────────────────────────────────────────────────────
#  LOOP DE SIMULAÇÃO COM GRAVAÇÃO NO BANCO (Fase 3 standalone)
# ─────────────────────────────────────────────────────────

def rodar_simulacao_iot(
    id_talhao: int = 1,
    n_ciclos: int = 10,
    intervalo_s: float = 1.0,
    n_status: int = 0,
    p_status: int = 0,
    k_status: int = 0,
    verbose: bool = True,
) -> list:
    """
    Executa N ciclos de leitura dos sensores e persiste no banco (Fase 2).
    Retorna a lista de leituras realizadas.
    """
    sensor   = SensorTomateIoT()
    leituras = []

    if verbose:
        print(f"\n{'═'*60}")
        print("   🤖 FARMTECH — SIMULAÇÃO IoT (FASE 3)")
        print(f"   Talhão ID: {id_talhao} | Ciclos: {n_ciclos}")
        print(f"{'═'*60}")

    for i in range(n_ciclos):
        dados = sensor.ler_sensores_ao_vivo(n_status, p_status, k_status)

        # Persiste no banco
        n_str = "DEFICIENTE" if dados["DEFICIENTE_N"] else "OK"
        p_str = "DEFICIENTE" if dados["DEFICIENTE_P"] else "OK"
        k_str = "DEFICIENTE" if dados["DEFICIENTE_K"] else "OK"

        id_l = inserir_leitura(
            id_talhao=id_talhao,
            umidade=dados["UMIDADE_SOLO"],
            ph=dados["PH_CALCULADO"],
            nutriente_n=n_str,
            nutriente_p=p_str,
            nutriente_k=k_str,
            status_bomba=dados["STATUS_BOMBA"],
        )

        # Dispara alertas automaticamente
        if dados["STATUS_BOMBA"] == "LIGADA":
            registrar_alerta(
                tipo="UMIDADE_BAIXA",
                mensagem=f"⚠️ Umidade {dados['UMIDADE_SOLO']}% abaixo do limite. Bomba ativada.",
                id_leitura=id_l,
            )
        if dados["FERTIRRIGACAO"]:
            registrar_alerta(
                tipo="FERTIRRIGACAO",
                mensagem=f"🧪 pH {dados['PH_CALCULADO']} fora do ideal. Fertirrigação de correção necessária.",
                id_leitura=id_l,
            )

        leituras.append(dados)

        if verbose:
            bomba_icon = "🔴" if dados["STATUS_BOMBA"] == "LIGADA" else "🟢"
            print(
                f"  [{i+1:02d}] {dados['timestamp']}  |  "
                f"U={dados['UMIDADE_SOLO']:5.1f}%  "
                f"pH={dados['PH_CALCULADO']:4.2f}  "
                f"Bomba: {bomba_icon} {dados['STATUS_BOMBA']}"
                + ("  💉 FERTIRRIGAÇÃO" if dados["FERTIRRIGACAO"] else "")
            )

        time.sleep(intervalo_s)

    if verbose:
        print(f"\n✅ {n_ciclos} leituras gravadas no banco (Talhão ID={id_talhao})")

    return leituras


# ─────────────────────────────────────────────────────────
#  EXECUÇÃO STANDALONE
# ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 Iniciando Fase 3 — Simulação IoT ESP32...")
    inicializar_banco()
    rodar_simulacao_iot(id_talhao=1, n_ciclos=8, intervalo_s=0.5, verbose=True)
    print("\n✅ Fase 3 concluída com sucesso!")
