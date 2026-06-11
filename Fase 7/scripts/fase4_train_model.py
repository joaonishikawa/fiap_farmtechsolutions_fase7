"""
FARMTECH SOLUTIONS — FASE 4
Treinamento dos Modelos de Machine Learning (Scikit-Learn)

Modelos treinados:
  1. Regressão Linear → Volume de Irrigação (L/m²)
  2. Regressão Linear → Rendimento Estimado (%)

Os binários .pkl são salvos em src/modelos/ e carregados pelo dashboard.
"""

import os
import pickle
import numpy as np
import pandas as pd
from sklearn.linear_model    import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn                 import metrics

SEED = 42
np.random.seed(SEED)


def gerar_dataset_sintetico(n: int = 300) -> pd.DataFrame:
    """Gera dataset sintético espelhando as condições do talhão de tomate."""
    umidade   = np.random.uniform(30.0, 85.0, n)
    ph        = np.random.uniform(4.0,  7.5,  n)
    falta_n   = np.random.choice([0, 1], size=n, p=[0.7, 0.3])
    falta_p   = np.random.choice([0, 1], size=n, p=[0.7, 0.3])
    falta_k   = np.random.choice([0, 1], size=n, p=[0.7, 0.3])

    # ── Regra de negócio: irrigação depende de umidade e pH ──────
    volume_irrigacao = np.maximum(
        0.0,
        (60.0 - umidade) * 1.5
        + (6.5 - ph) * 2.0
        + np.random.normal(0, 2, n),
    )

    # ── Regra de negócio: rendimento penalizado por NPK e pH ─────
    distancia_ph      = np.abs(ph - 6.15)
    penalidade_npk    = falta_n * 18.0 + falta_p * 12.0 + falta_k * 15.0
    rendimento        = np.clip(
        100.0
        - distancia_ph * 12.0
        - np.maximum(0.0, 60.0 - umidade) * 0.7
        - penalidade_npk
        + np.random.normal(0, 3, n),
        0.0, 100.0,
    )

    return pd.DataFrame({
        "UMIDADE_SOLO":      umidade,
        "PH_CALCULADO":      ph,
        "DEFICIENTE_N":      falta_n,
        "DEFICIENTE_P":      falta_p,
        "DEFICIENTE_K":      falta_k,
        "VOLUME_IRRIGACAO":  volume_irrigacao,
        "RENDIMENTO_ESTIMADO": rendimento,
    })


def treinar_e_salvar(verbose: bool = True) -> dict:
    """
    Treina ambos os modelos e salva os .pkl.
    Retorna dicionário com as métricas de validação.
    """
    df = gerar_dataset_sintetico(300)

    os.makedirs("src/dados",   exist_ok=True)
    os.makedirs("src/modelos", exist_ok=True)
    df.to_csv("src/dados/dados_produtividade_tomate.csv", index=False)

    # ── Features ──────────────────────────────────────────────────
    X_irrig = df[["UMIDADE_SOLO", "PH_CALCULADO"]]
    X_rend  = df[["UMIDADE_SOLO", "PH_CALCULADO",
                  "DEFICIENTE_N", "DEFICIENTE_P", "DEFICIENTE_K"]]
    y_irrig = df["VOLUME_IRRIGACAO"]
    y_rend  = df["RENDIMENTO_ESTIMADO"]

    # ── Split ─────────────────────────────────────────────────────
    Xi_tr, Xi_te, yi_tr, yi_te = train_test_split(X_irrig, y_irrig, test_size=0.3, random_state=SEED)
    Xr_tr, Xr_te, yr_tr, yr_te = train_test_split(X_rend,  y_rend,  test_size=0.3, random_state=SEED)

    # ── Treino ────────────────────────────────────────────────────
    m_irrig = LinearRegression()
    m_irrig.fit(Xi_tr, yi_tr)

    m_rend = LinearRegression()
    m_rend.fit(Xr_tr, yr_tr)

    # ── Métricas ──────────────────────────────────────────────────
    r2_irrig = metrics.r2_score(yi_te, m_irrig.predict(Xi_te))
    r2_rend  = metrics.r2_score(yr_te, m_rend.predict(Xr_te))

    resultado_metricas = {
        "r2_irrigacao": round(r2_irrig, 4),
        "r2_rendimento": round(r2_rend, 4),
        "n_amostras":   len(df),
    }

    # ── Serialização ──────────────────────────────────────────────
    with open("src/modelos/model_irrigacao.pkl", "wb") as f:
        pickle.dump(m_irrig, f)
    with open("src/modelos/model_rendimento.pkl", "wb") as f:
        pickle.dump(m_rend, f)

    if verbose:
        sep = "═" * 55
        print(f"\n{sep}")
        print("   📊 FARMTECH — RELATÓRIO DE TREINAMENTO (FASE 4)")
        print(sep)
        print(f"   🔹 MODELO 1 (IRRIGAÇÃO)  R² = {r2_irrig:.4f}")
        print(f"   🔹 MODELO 2 (RENDIMENTO) R² = {r2_rend:.4f}")
        print(f"   📦 Modelos salvos em src/modelos/")
        print(f"{sep}\n")

    return resultado_metricas


# ─────────────────────────────────────────────────────────
#  EXECUÇÃO STANDALONE
# ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 Iniciando Fase 4 — Treinamento dos Modelos de IA...")
    treinar_e_salvar(verbose=True)
    print("✅ Fase 4 concluída com sucesso!")
