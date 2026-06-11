# 🌿 FarmTech Solutions — Sistema Integrado de Gestão Agrícola
## Fase 7 — Consolidação das Fases 1 a 6

> **Projeto Acadêmico — FIAP · IA para Devs**    
> Grupo: João Pedro Nishikawa ALves | RM: 562376; Gustavo Trindade Soares | RM: 567848; Guilherme Filartiga | RM: 568034

---

## 🎥 Vídeo Demonstrativo

> 📺 [Assista no YouTube — não listado](https://youtu.be/sg-xT4bwjFQ)

---

## 📋 Descrição do Projeto

O sistema FarmTech Solutions é uma plataforma integrada de **agricultura cognitiva** que une IoT, Machine Learning, Cloud Computing e Visão Computacional para gerenciar talhões de plantio em tempo real.

Esta **Fase 7** consolida todas as entregas anteriores em um único projeto Python, acessível por um Dashboard Streamlit com botões/abas para cada módulo, e implementa um serviço de mensageria AWS SNS para alertas automáticos.

---

## 🏗️ Arquitetura do Sistema

```
farmtech_fase7/
├── dashboard_fase7.py              ← PONTO DE ENTRADA (streamlit run)
├── requirements.txt
├── README.md
│
├── scripts/
│   ├── __init__.py
│   ├── fase1_calculo_area.py       ← Cálculo de área + insumos
│   ├── fase2_banco_dados.py        ← CRUD SQLite (substituto Oracle)
│   ├── fase3_iot_simulador.py      ← Simulação ESP32 + sensores
│   ├── fase4_train_model.py        ← Treinamento Scikit-Learn (.pkl)
│   ├── fase5_alertas_aws.py        ← Mensageria AWS SNS
│   └── fase6_visao_computacional.py← Classificação RGB de plantações
│
└── src/
    ├── dados/
    │   ├── farmtech.db             ← Banco SQLite (gerado em runtime)
    │   ├── dados_produtividade_tomate.csv
    │   └── fase1_resultado.json
    ├── modelos/
    │   ├── model_irrigacao.pkl     ← Gerado pelo fase4_train_model.py
    │   └── model_rendimento.pkl
    ├── iot/
    │   └── main.ino                ← Código ESP32 (Wokwi / hardware)
    └── visao_computacional/
        └── (imagens de lavoura)
```

---

## 🚀 Como Executar

### 1. Clonar o repositório

```bash
git clone https://github.com/joaonishikawa/fiap_farmtechsolutions_fase7.git
cd fiap_farmtechsolutions_fase7
```

### 2. Instalar dependências

```bash
pip install -r requirements.txt
```

### 3. Inicializar o banco e treinar os modelos

```bash
python scripts/fase2_banco_dados.py
python scripts/fase4_train_model.py
```

### 4. Subir o dashboard

```bash
streamlit run dashboard_fase7.py
```

---

## 🖥️ Execução de Cada Fase pelo Terminal

| Fase | Comando | Descrição |
|------|---------|-----------|
| Fase 1 | `python scripts/fase1_calculo_area.py` | Calcula área e insumos |
| Fase 2 | `python scripts/fase2_banco_dados.py` | Inicializa banco + CRUD |
| Fase 3 | `python scripts/fase3_iot_simulador.py` | Roda simulação IoT (10 ciclos) |
| Fase 4 | `python scripts/fase4_train_model.py` | Treina e salva os modelos .pkl |
| Fase 5 | `python scripts/fase5_alertas_aws.py` | Testa envio de alertas SNS |
| Fase 6 | `python scripts/fase6_visao_computacional.py` | Classifica imagens sintéticas |
| Fase 7 | `streamlit run dashboard_fase7.py` | Abre o painel integrado |

---

## 📦 Fases — Resumo de Cada Entrega

### Fase 1 — Cálculo de Área e Insumos
- Cálculo de área para talhões **retangulares, circulares e triangulares**
- Dimensionamento de **água, fertilizante e quantidade de plantas**
- Parâmetros agronômicos para Tomate, Milho e Soja
- Arquivo: `scripts/fase1_calculo_area.py`

### Fase 2 — Banco de Dados Estruturado
- Banco **SQLite** com 4 tabelas: `TALHOES`, `LEITURAS`, `ALERTAS`, `CULTURAS`
- **CRUD completo** para cada entidade
- Chaves estrangeiras e constraints agronômicas (`CHECK`)
- Arquivo: `scripts/fase2_banco_dados.py`

### Fase 3 — IoT e Automação com ESP32
- Simulador Python espelhando o **circuito Wokwi** (DHT22 + LDR + 3 botões + Relé)
- Lógica de **irrigação automática** baseada em umidade e pH
- **Fertirrigação** de correção quando pH está fora do ideal
- Código embarcado: `src/iot/main.ino`
- Arquivo Python: `scripts/fase3_iot_simulador.py`

### Fase 4 — Machine Learning (Scikit-Learn)
- Geração de dataset sintético com 300 amostras (reproduzível)
- **Modelo 1:** Regressão Linear → Volume de Irrigação (R² ≈ 0.95)
- **Modelo 2:** Regressão Linear → Rendimento Estimado (R² ≈ 0.93)
- Modelos serializados em `.pkl` para uso no dashboard
- Arquivo: `scripts/fase4_train_model.py`

### Fase 5 — Cloud AWS + Mensageria SNS
- Serviço de alertas via **AWS SNS** (email + SMS)
- Modo simulado ativo sem configuração de credenciais
- Gatilhos: Umidade < 60%, pH fora do ideal, deficiência NPK, detecção por visão computacional
- Variáveis de ambiente necessárias (`.env`): `AWS_REGION`, `SNS_TOPIC_ARN`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`
- Arquivo: `scripts/fase5_alertas_aws.py`

### Fase 6 — Visão Computacional
- Classificador de saúde das plantações por **análise de histograma RGB**
- Classes: `SAUDAVEL`, `PRAGA`, `DOENCA`, `CRESCIMENTO_IRREGULAR`
- Suporta imagens reais (upload) ou simulação sintética
- Ações corretivas mapeadas por classe
- Arquivo: `scripts/fase6_visao_computacional.py`

### Fase 7 — Integração Total
- Dashboard **Streamlit** unificado com navegação por abas/botões
- Cada fase acessível via sidebar ou comando de terminal
- Persistência no banco (SQLite) integrada ao IoT e alertas
- Arquivo: `dashboard_fase7.py`

---

## 📡 Serviço de Alertas AWS SNS (Fase 5 + 7)

### Configuração

1. Crie um **tópico SNS** no console AWS
2. Adicione subscriptions de **Email** e/ou **SMS**
3. Configure as variáveis de ambiente:

```bash
export AWS_REGION=us-east-1
export SNS_TOPIC_ARN=arn:aws:sns:us-east-1:XXXXXXXXXX:farmtech-alertas
export AWS_ACCESS_KEY_ID=AKIAXXXXXXXXXXXXXXXX
export AWS_SECRET_ACCESS_KEY=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

### Alertas disparados automaticamente

| Condição | Tipo | Canal |
|----------|------|-------|
| Umidade < 60% | CRÍTICO | Email + SMS |
| pH < 5.5 ou > 6.8 | QUÍMICO | Email |
| Deficiência N, P ou K | NUTRICIONAL | Email |
| Visão: Praga/Doença detectada | VISUAL | Email + SMS |

---

## 🗄️ Modelo Entidade-Relacionamento (MER) — Fase 2

```
CULTURAS ─────────────────────────┐
  PK: ID_CULTURA                  │ 1:N
  NOME, PH_IDEAL_MIN/MAX          │
  UMIDADE_MIN/MAX_PCT             │
                                  ▼
TALHOES ──────────────────────────┐
  PK: ID_TALHAO                   │ 1:N
  NOME, AREA_M2                   │
  FK: ID_CULTURA → CULTURAS       │
                                  ▼
LEITURAS ─────────────────────────┐
  PK: ID_LEITURA                  │ 1:N
  FK: ID_TALHAO → TALHOES         │
  DATA_HORA, UMIDADE_SOLO         │
  PH_CALCULADO, N/P/K, BOMBA      │
                                  ▼
ALERTAS
  PK: ID_ALERTA
  FK: ID_LEITURA → LEITURAS
  TIPO, MENSAGEM, ENVIADO
```

---

## 🔌 Circuito ESP32 (Wokwi)

![Circuito Wokwi](assets/circuito_wokwi.png)

| Pino GPIO | Sensor/Atuador | Função |
|-----------|----------------|--------|
| GPIO 15 | DHT22 | Umidade do solo |
| GPIO 34 | LDR | pH do solo (analógico) |
| GPIO 12 | Botão Verde N | Estado Nitrogênio |
| GPIO 14 | Botão Verde P | Estado Fósforo |
| GPIO 27 | Botão Verde K | Estado Potássio |
| GPIO 2 | Relé Azul | Bomba de irrigação |

---

## 📊 Métricas dos Modelos de ML (Fase 4)

| Modelo | Features de Entrada | R² Score |
|--------|--------------------|---------:|
| Irrigação (L/m²) | Umidade, pH | ~0.95 |
| Rendimento (%) | Umidade, pH, N, P, K | ~0.93 |

---

## 👥 Autoria

| Nome | RM |
|------|----|
| Guilherme Filartiga | 568034 |
| João Pedro Nishikawa Alves | 562376 |
| Gustavo Trindade Soares | 567848 |

---

## 📎 Links

- 📺 [Vídeo Demonstrativo (YouTube)](https://youtu.be/sg-xT4bwjFQ)
- 🐙 [Repositório GitHub](https://github.com/joaonishikawa/fiap_farmtechsolutions_fase7.git)
- 🏫 [FIAP](https://www.fiap.com.br)
