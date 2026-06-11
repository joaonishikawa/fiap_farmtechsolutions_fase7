/*
 * FARMTECH SOLUTIONS — FASE 3
 * Sistema de Irrigação Automatizada com ESP32
 *
 * Hardware (Wokwi):
 *   GPIO 15 → DHT22 (Umidade do Solo)
 *   GPIO 34 → LDR   (Sensor de pH analógico)
 *   GPIO 12 → Botão Nitrogênio (N)
 *   GPIO 14 → Botão Fósforo (P)
 *   GPIO 27 → Botão Potássio (K)
 *   GPIO 2  → Relé (Bomba d'água)
 *
 * Cultura: Tomate
 *   pH ideal: 5.5 – 6.8
 *   Umidade ideal: > 60%
 */

#include <DHT.h>

// ── Definição de Pinos ──────────────────────────────────
#define DHTPIN     15
#define DHTTYPE    DHT22
#define PINO_LDR   34
#define PINO_N     12
#define PINO_P     14
#define PINO_K     27
#define PINO_RELE  2

// ── Limites Agronômicos (Cultura: Tomate) ───────────────
#define UMIDADE_MINIMA   60.0
#define PH_IDEAL_MIN     5.5
#define PH_IDEAL_MAX     6.8

// ── Impacto NPK no pH ────────────────────────────────────
#define IMPACTO_N_PH    -1.5
#define IMPACTO_P_PH    -0.5
#define IMPACTO_K_PH    -1.0

DHT dht(DHTPIN, DHTTYPE);

int   ciclo         = 0;
float phBase        = 6.2;   // pH inicial calibrado

// ─────────────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  dht.begin();

  pinMode(PINO_N,    INPUT_PULLUP);
  pinMode(PINO_P,    INPUT_PULLUP);
  pinMode(PINO_K,    INPUT_PULLUP);
  pinMode(PINO_RELE, OUTPUT);
  digitalWrite(PINO_RELE, LOW);

  Serial.println("╔═══════════════════════════════════════════╗");
  Serial.println("║  FARMTECH SOLUTIONS — Sistema IoT (F3)   ║");
  Serial.println("║  Cultura: Tomate  │  ESP32 + Wokwi       ║");
  Serial.println("╚═══════════════════════════════════════════╝");
  delay(1000);
}

// ─────────────────────────────────────────────────────────
void loop() {
  ciclo++;

  // ── 1. Leitura dos Sensores ────────────────────────────
  float umidade = dht.readHumidity();
  if (isnan(umidade)) { umidade = 65.0; }  // fallback se DHT falhar

  // LDR → pH (mapeamento linear: 0–4095 ADC → 0.0–14.0 pH)
  int   valorLDR = analogRead(PINO_LDR);
  phBase = map(valorLDR, 0, 4095, 0, 1400) / 100.0;

  // ── 2. Estado dos Botões NPK (lógica invertida: LOW = PRESSIONADO = DEFICIENTE)
  bool defN = (digitalRead(PINO_N) == LOW);
  bool defP = (digitalRead(PINO_P) == LOW);
  bool defK = (digitalRead(PINO_K) == LOW);

  // ── 3. Cálculo do pH Final com Influência NPK ──────────
  float phFinal = phBase;
  if (defN) phFinal += IMPACTO_N_PH;
  if (defP) phFinal += IMPACTO_P_PH;
  if (defK) phFinal += IMPACTO_K_PH;
  phFinal = constrain(phFinal, 3.0, 14.0);

  // ── 4. Lógica de Controle da Bomba ─────────────────────
  bool bombaLigada     = (umidade < UMIDADE_MINIMA);
  bool phForaDoIdeal   = (phFinal < PH_IDEAL_MIN || phFinal > PH_IDEAL_MAX);
  bool fertirrigacao   = bombaLigada && phForaDoIdeal;

  digitalWrite(PINO_RELE, bombaLigada ? HIGH : LOW);

  // ── 5. Serial Monitor ──────────────────────────────────
  Serial.println("─────────────────────────────────────────────");
  Serial.printf("Ciclo #%d\n", ciclo);
  Serial.printf("  Umidade (DHT22)  : %.1f%%\n", umidade);
  Serial.printf("  pH Base (LDR)    : %.2f\n",   phBase);
  Serial.printf("  pH Final (c/NPK) : %.2f\n",   phFinal);
  Serial.printf("  Nitrogênio  (N)  : %s\n",     defN ? "DEFICIENTE ⚠️" : "OK ✅");
  Serial.printf("  Fósforo     (P)  : %s\n",     defP ? "DEFICIENTE ⚠️" : "OK ✅");
  Serial.printf("  Potássio    (K)  : %s\n",     defK ? "DEFICIENTE ⚠️" : "OK ✅");

  if (bombaLigada) {
    if (fertirrigacao) {
      Serial.println("  Bomba (Relé)     : 🔴 LIGADA  →  💉 FERTIRRIGAÇÃO DE CORREÇÃO ATIVA");
    } else {
      Serial.println("  Bomba (Relé)     : 🔴 LIGADA  →  💧 Irrigação Comum");
    }
  } else {
    Serial.println("  Bomba (Relé)     : 🟢 DESLIGADA  (Umidade ideal atingida)");
  }

  // ── 6. Serial Plotter (CSV) — para visualização no IDE ─
  // Formato: Umidade,pH
  Serial.printf("%.1f,%.2f\n", umidade, phFinal);

  delay(2000);  // Leitura a cada 2 segundos
}
