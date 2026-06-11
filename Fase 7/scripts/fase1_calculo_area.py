"""
FARMTECH SOLUTIONS — FASE 1
Cálculo de Área de Plantio e Manejo de Insumos

Este módulo calcula as áreas de plantio baseado nas dimensões do talhão,
e determina a quantidade de insumos necessários (água, fertilizante, etc.)
para a cultura do Tomate.
"""

import math
import json
import os
from datetime import datetime

# ─────────────────────────────────────────────────────────
#  CONFIGURAÇÕES AGRONÔMICAS (Cultura: Tomate)
# ─────────────────────────────────────────────────────────
PARAMETROS_TOMATE = {
    "agua_litros_por_m2":      4.5,   # L/m²/dia em fase de frutificação
    "fertilizante_g_por_m2":   8.0,   # g NPK/m² por semana
    "espacamento_m":           0.5,   # metros entre plantas
    "plantas_por_m2":          4.0,   # plantas por m²
    "ph_ideal_min":            5.5,
    "ph_ideal_max":            6.8,
    "umidade_ideal_min":       60.0,
    "umidade_ideal_max":       80.0,
}

CULTURAS_SUPORTADAS = {
    "tomate":  PARAMETROS_TOMATE,
    "milho":   {"agua_litros_por_m2": 3.0, "fertilizante_g_por_m2": 6.0,
                "espacamento_m": 0.8, "plantas_por_m2": 1.56,
                "ph_ideal_min": 5.8, "ph_ideal_max": 7.0,
                "umidade_ideal_min": 55.0, "umidade_ideal_max": 75.0},
    "soja":    {"agua_litros_por_m2": 3.5, "fertilizante_g_por_m2": 7.0,
                "espacamento_m": 0.6, "plantas_por_m2": 2.78,
                "ph_ideal_min": 6.0, "ph_ideal_max": 7.0,
                "umidade_ideal_min": 60.0, "umidade_ideal_max": 80.0},
}


# ─────────────────────────────────────────────────────────
#  FUNÇÕES DE CÁLCULO
# ─────────────────────────────────────────────────────────

def calcular_area_retangular(comprimento_m: float, largura_m: float) -> float:
    """Calcula a área de um talhão retangular em m²."""
    if comprimento_m <= 0 or largura_m <= 0:
        raise ValueError("Dimensões devem ser positivas.")
    return round(comprimento_m * largura_m, 2)


def calcular_area_circular(raio_m: float) -> float:
    """Calcula a área de um talhão circular em m²."""
    if raio_m <= 0:
        raise ValueError("Raio deve ser positivo.")
    return round(math.pi * raio_m ** 2, 2)


def calcular_area_triangular(base_m: float, altura_m: float) -> float:
    """Calcula a área de um talhão triangular em m²."""
    if base_m <= 0 or altura_m <= 0:
        raise ValueError("Dimensões devem ser positivas.")
    return round((base_m * altura_m) / 2, 2)


def calcular_insumos(area_m2: float, cultura: str = "tomate", dias: int = 7) -> dict:
    """
    Calcula os insumos necessários para a área e cultura informadas.

    Returns:
        dict com volume de água (litros), fertilizante (kg), estimativa de plantas
    """
    cultura = cultura.lower()
    if cultura not in CULTURAS_SUPORTADAS:
        raise ValueError(f"Cultura '{cultura}' não suportada. Use: {list(CULTURAS_SUPORTADAS.keys())}")

    params = CULTURAS_SUPORTADAS[cultura]

    agua_total_l    = round(area_m2 * params["agua_litros_por_m2"] * dias, 2)
    fertilizante_g  = round(area_m2 * params["fertilizante_g_por_m2"], 2)
    n_plantas       = int(area_m2 * params["plantas_por_m2"])

    return {
        "cultura":               cultura,
        "area_m2":               area_m2,
        "dias_calculados":       dias,
        "agua_total_litros":     agua_total_l,
        "fertilizante_total_kg": round(fertilizante_g / 1000, 4),
        "plantas_estimadas":     n_plantas,
        "ph_ideal":              f"{params['ph_ideal_min']} – {params['ph_ideal_max']}",
        "umidade_ideal_pct":     f"{params['umidade_ideal_min']} – {params['umidade_ideal_max']}%",
        "timestamp":             datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def salvar_resultado(resultado: dict, caminho: str) -> None:
    """Salva o resultado em JSON para uso futuro."""
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=4)
    print(f"💾 Resultado salvo em: {caminho}")


def exibir_relatorio(resultado: dict) -> None:
    """Imprime um relatório formatado no terminal."""
    sep = "═" * 55
    print(f"\n{sep}")
    print("   🌱 FARMTECH — RELATÓRIO DE INSUMOS (FASE 1)")
    print(sep)
    print(f"   Cultura             : {resultado['cultura'].upper()}")
    print(f"   Área do Talhão      : {resultado['area_m2']} m²")
    print(f"   Período calculado   : {resultado['dias_calculados']} dias")
    print(f"   💧 Água necessária  : {resultado['agua_total_litros']} L")
    print(f"   🧪 Fertilizante     : {resultado['fertilizante_total_kg']} kg")
    print(f"   🌿 Plantas          : {resultado['plantas_estimadas']} unidades")
    print(f"   pH ideal            : {resultado['ph_ideal']}")
    print(f"   Umidade ideal       : {resultado['umidade_ideal_pct']}")
    print(f"   Gerado em           : {resultado['timestamp']}")
    print(f"{sep}\n")


# ─────────────────────────────────────────────────────────
#  EXECUÇÃO STANDALONE (python scripts/fase1_calculo_area.py)
# ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🚀 Iniciando Fase 1 — Cálculo de Área e Insumos...")

    # Exemplo: talhão retangular 50m x 30m, cultura tomate, 7 dias
    area = calcular_area_retangular(50, 30)
    resultado = calcular_insumos(area, cultura="tomate", dias=7)
    exibir_relatorio(resultado)
    salvar_resultado(resultado, "src/dados/fase1_resultado.json")

    # Exemplo 2: talhão circular raio 20m, milho
    area2 = calcular_area_circular(20)
    resultado2 = calcular_insumos(area2, cultura="milho", dias=14)
    exibir_relatorio(resultado2)

    print("✅ Fase 1 concluída com sucesso!")
