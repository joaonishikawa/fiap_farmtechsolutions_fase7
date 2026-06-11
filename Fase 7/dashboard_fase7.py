"""
FARMTECH SOLUTIONS — FASE 7
Dashboard Integrado — Consolidação de Todas as Fases (1 a 6)

Execute com:
    streamlit run dashboard_fase7.py

Cada fase pode ser disparada via botão no menu lateral ou
executada diretamente pelo terminal:
    python scripts/fase1_calculo_area.py
    python scripts/fase2_banco_dados.py
    python scripts/fase3_iot_simulador.py
    python scripts/fase4_train_model.py
    python scripts/fase5_alertas_aws.py
    python scripts/fase6_visao_computacional.py
"""

import sys
import os
import time
import pickle
import subprocess
import numpy as np
import pandas as pd
import streamlit as st

# ─── Garante que os imports internos funcionem ────────────────────────────────
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# ─────────────────────────────────────────────────────────
#  CONFIGURAÇÃO DA PÁGINA
# ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FarmTech Solutions — Fase 7",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────
#  ESTILOS GLOBAIS
# ─────────────────────────────────────────────────────────
st.markdown("""
<style>
    .fase-badge {
        background: #1e3a2f; color: #4ade80;
        padding: 2px 10px; border-radius: 12px;
        font-size: 0.78em; font-weight: 700; letter-spacing: 0.5px;
    }
    .kpi-box {
        background: #0f2d1e; border: 1px solid #2d6a4f;
        border-radius: 10px; padding: 16px; text-align: center;
    }
    .stButton>button {
        background-color: #2d6a4f !important;
        color: white !important; border-radius: 8px !important;
        font-weight: 600 !important;
    }
    .alerta-critico {background: #3b0f0f; border-left: 4px solid #ef4444;
                      padding: 10px; border-radius: 6px; margin: 4px 0;}
    .alerta-ok     {background: #0f2d1e; border-left: 4px solid #4ade80;
                     padding: 10px; border-radius: 6px; margin: 4px 0;}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────
#  HEADER PRINCIPAL
# ─────────────────────────────────────────────────────────
col_logo, col_titulo = st.columns([1, 9])
with col_logo:
    st.markdown("# 🌿")
with col_titulo:
    st.title("FarmTech Solutions — Sistema Integrado")
    st.caption("Fase 7 · Consolidação das Fases 1–6 · Agricultura Cognitiva com IoT, IA e Cloud")

st.markdown("---")

# ─────────────────────────────────────────────────────────
#  MENU LATERAL — NAVEGAÇÃO E CONTROLES
# ─────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/WheatField.jpg/320px-WheatField.jpg",
             use_container_width=True)
    st.markdown("## ⚙️ Painel de Controle")
    pagina = st.radio(
        "Navegar para:",
        ["🏠 Visão Geral",
         "1️⃣ Fase 1 — Cálculo de Área",
         "2️⃣ Fase 2 — Banco de Dados",
         "3️⃣ Fase 3 — IoT / Sensores",
         "4️⃣ Fase 4 — Machine Learning",
         "6️⃣ Fase 6 — Visão Computacional",
         "📡 Fase 5 — Alertas AWS SNS"],
        key="nav",
    )
    st.markdown("---")

    # ── Configurações globais ─────────────────────────────
    st.subheader("🌱 Configurações Globais")
    cultura_global = st.selectbox("Cultura monitorada", ["tomate", "milho", "soja"])
    talhao_global  = st.text_input("Nome do Talhão", value="Talhão Norte")

    st.markdown("---")
    st.markdown(
        "<small>FarmTech Solutions © 2026<br>"
        "FIAP — IA para Devs — Fase 7</small>",
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────
#  HELPERS — IMPORTS LAZY (evita falha se dependência ausente)
# ─────────────────────────────────────────────────────────

@st.cache_resource(show_spinner="Carregando modelos de IA...")
def _carregar_modelos():
    """Tenta carregar os .pkl; treina na hora se não existirem."""
    try:
        with open("src/modelos/model_irrigacao.pkl", "rb") as f:
            m_irrig = pickle.load(f)
        with open("src/modelos/model_rendimento.pkl", "rb") as f:
            m_rend = pickle.load(f)
        return m_irrig, m_rend, True
    except Exception:
        return None, None, False


def _garantir_banco():
    try:
        from scripts.fase2_banco_dados import inicializar_banco
        inicializar_banco()
        return True
    except Exception as e:
        st.error(f"Erro ao inicializar banco: {e}")
        return False


# ─────────────────────────────────────────────────────────
#  PÁGINA: VISÃO GERAL
# ─────────────────────────────────────────────────────────
if pagina == "🏠 Visão Geral":
    st.subheader("🌾 Resumo do Sistema FarmTech Solutions")

    # Cards de fases
    fases = [
        ("1️⃣", "Fase 1", "Cálculo de Área & Insumos",     "✅ Implementado"),
        ("2️⃣", "Fase 2", "Banco de Dados SQLite/Oracle",   "✅ Implementado"),
        ("3️⃣", "Fase 3", "IoT ESP32 + Sensores",           "✅ Implementado"),
        ("4️⃣", "Fase 4", "Dashboard ML (Scikit-Learn)",    "✅ Implementado"),
        ("☁️", "Fase 5", "Cloud AWS + Segurança",           "✅ SNS Configurado"),
        ("👁️", "Fase 6", "Visão Computacional (YOLO→RGB)", "✅ Implementado"),
        ("🔗", "Fase 7", "Integração Completa",             "✅ Esta Dashboard"),
    ]
    cols = st.columns(4)
    for i, (icon, fase, desc, status) in enumerate(fases):
        with cols[i % 4]:
            st.markdown(f"""
            <div class="kpi-box">
                <div style="font-size:1.8em">{icon}</div>
                <strong>{fase}</strong><br>
                <small>{desc}</small><br>
                <span class="fase-badge">{status}</span>
            </div><br>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("📐 Arquitetura do Sistema")
    st.markdown("""
```
┌─────────────────────────────────────────────────────────┐
│               FARMTECH SOLUTIONS — FASE 7               │
├─────────────────┬───────────────────┬───────────────────┤
│   COLETA (F1)   │    SENSORES (F3)  │  VISÃO COMP (F6)  │
│  Área + Insumos │  ESP32 + DHT22    │  Análise RGB       │
│  (Python)       │  + LDR + Relé     │  Detecção Pragas  │
├─────────────────┴───────────────────┴───────────────────┤
│              BANCO DE DADOS — FASE 2 (SQLite)           │
│        TALHOES / LEITURAS / ALERTAS / CULTURAS          │
├─────────────────────────────────────────────────────────┤
│         MACHINE LEARNING — FASE 4 (Scikit-Learn)        │
│   Modelo Irrigação (R²≈0.95) + Modelo Rendimento        │
├─────────────────────────────────────────────────────────┤
│             CLOUD AWS — FASE 5 (SNS + EC2)              │
│     Alertas por E-mail / SMS para funcionários          │
├─────────────────────────────────────────────────────────┤
│         DASHBOARD INTEGRADO — FASE 7 (Streamlit)        │
│         Visualização + Ações + Alertas em Tempo Real    │
└─────────────────────────────────────────────────────────┘
```
    """)

    st.markdown("---")
    st.subheader("🚀 Inicialização Rápida do Sistema")
    if st.button("🔧 Inicializar Banco de Dados (Fase 2)"):
        with st.spinner("Inicializando banco..."):
            ok = _garantir_banco()
        if ok:
            st.success("✅ Banco de dados inicializado com sucesso!")

    if st.button("🤖 Treinar Modelos de IA (Fase 4)"):
        with st.spinner("Treinando modelos..."):
            try:
                from scripts.fase4_train_model import treinar_e_salvar
                metricas = treinar_e_salvar(verbose=False)
                _carregar_modelos.clear()
                st.success(
                    f"✅ Modelos treinados!  "
                    f"R² Irrigação={metricas['r2_irrigacao']}  |  "
                    f"R² Rendimento={metricas['r2_rendimento']}"
                )
            except Exception as e:
                st.error(f"Erro ao treinar: {e}")


# ─────────────────────────────────────────────────────────
#  PÁGINA: FASE 1
# ─────────────────────────────────────────────────────────
elif pagina == "1️⃣ Fase 1 — Cálculo de Área":
    st.subheader("1️⃣ Fase 1 — Cálculo de Área de Plantio & Insumos")

    try:
        from scripts.fase1_calculo_area import (
            calcular_area_retangular, calcular_area_circular,
            calcular_area_triangular, calcular_insumos,
        )

        forma = st.selectbox("Formato do Talhão", ["Retangular", "Circular", "Triangular"])

        col1, col2 = st.columns(2)
        with col1:
            if forma == "Retangular":
                comp = st.number_input("Comprimento (m)", value=50.0, min_value=1.0)
                larg = st.number_input("Largura (m)",     value=30.0, min_value=1.0)
                area = calcular_area_retangular(comp, larg)
            elif forma == "Circular":
                raio = st.number_input("Raio (m)", value=20.0, min_value=1.0)
                area = calcular_area_circular(raio)
            else:
                base = st.number_input("Base (m)",   value=40.0, min_value=1.0)
                alt  = st.number_input("Altura (m)", value=25.0, min_value=1.0)
                area = calcular_area_triangular(base, alt)

        with col2:
            dias = st.slider("Período (dias)", 1, 30, 7)
            cultura_f1 = st.selectbox("Cultura", ["tomate", "milho", "soja"], key="cult_f1")

        if st.button("📊 Calcular Insumos"):
            res = calcular_insumos(area, cultura=cultura_f1, dias=dias)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("📐 Área", f"{area:,.0f} m²")
            c2.metric("💧 Água Total", f"{res['agua_total_litros']:,.0f} L")
            c3.metric("🧪 Fertilizante", f"{res['fertilizante_total_kg']:.2f} kg")
            c4.metric("🌿 Plantas", f"{res['plantas_estimadas']:,}")

            st.info(
                f"**pH Ideal:** {res['ph_ideal']}  |  "
                f"**Umidade Ideal:** {res['umidade_ideal_pct']}"
            )

    except Exception as e:
        st.error(f"Erro na Fase 1: {e}")
        st.code("Execute: python scripts/fase1_calculo_area.py")


# ─────────────────────────────────────────────────────────
#  PÁGINA: FASE 2
# ─────────────────────────────────────────────────────────
elif pagina == "2️⃣ Fase 2 — Banco de Dados":
    st.subheader("2️⃣ Fase 2 — Banco de Dados Relacional (SQLite)")

    try:
        from scripts.fase2_banco_dados import (
            inicializar_banco, listar_talhoes, criar_talhao,
            buscar_todas_leituras, listar_alertas,
        )
        inicializar_banco()

        tab_talhoes, tab_leituras, tab_alertas = st.tabs(
            ["🗂️ Talhões", "📊 Leituras de Sensores", "🚨 Alertas"]
        )

        with tab_talhoes:
            st.markdown("#### Cadastro de Talhões")
            talhoes = listar_talhoes()
            if talhoes:
                st.dataframe(pd.DataFrame(talhoes), use_container_width=True)
            else:
                st.warning("Nenhum talhão cadastrado.")

            with st.expander("➕ Adicionar Talhão"):
                nome_t = st.text_input("Nome do Talhão")
                area_t = st.number_input("Área (m²)", value=1000.0)
                cult_t = st.selectbox("Cultura", [1, 2, 3],
                                      format_func=lambda x: ["Tomate","Milho","Soja"][x-1])
                if st.button("💾 Salvar Talhão"):
                    criar_talhao(nome_t, area_t, cult_t)
                    st.success(f"Talhão '{nome_t}' criado!")
                    st.rerun()

        with tab_leituras:
            st.markdown("#### Histórico de Leituras dos Sensores")
            leituras = buscar_todas_leituras()
            if leituras:
                df_l = pd.DataFrame(leituras)
                st.dataframe(df_l, use_container_width=True, height=350)
                # Gráfico de umidade
                if "UMIDADE_SOLO" in df_l.columns:
                    st.line_chart(df_l.set_index("ID_LEITURA")["UMIDADE_SOLO"])
            else:
                st.info("Nenhuma leitura ainda. Execute a Fase 3 para gerar dados.")

        with tab_alertas:
            st.markdown("#### Log de Alertas do Sistema")
            alertas = listar_alertas()
            if alertas:
                df_a = pd.DataFrame(alertas)
                st.dataframe(df_a, use_container_width=True, height=300)
            else:
                st.info("Nenhum alerta registrado.")

    except Exception as e:
        st.error(f"Erro na Fase 2: {e}")
        st.code("Execute: python scripts/fase2_banco_dados.py")


# ─────────────────────────────────────────────────────────
#  PÁGINA: FASE 3
# ─────────────────────────────────────────────────────────
elif pagina == "3️⃣ Fase 3 — IoT / Sensores":
    st.subheader("3️⃣ Fase 3 — Simulação IoT (ESP32 + DHT22 + LDR + Relé)")

    try:
        from scripts.fase3_iot_simulador import SensorTomateIoT
        from scripts.fase2_banco_dados   import inicializar_banco, listar_talhoes
        from scripts.fase5_alertas_aws   import verificar_e_alertar_leitura

        inicializar_banco()

        # Sidebar de configuração
        st.sidebar.markdown("---")
        st.sidebar.subheader("🕹️ Controles IoT")
        ativar  = st.sidebar.checkbox("▶️ Ativar Transmissão", value=True)
        freq    = st.sidebar.slider("Frequência (s)", 0.5, 3.0, 1.0)
        btn_n   = st.sidebar.checkbox("Deficiência de Nitrogênio (N)")
        btn_p   = st.sidebar.checkbox("Deficiência de Fósforo (P)")
        btn_k   = st.sidebar.checkbox("Deficiência de Potássio (K)")
        enviar_sns = st.sidebar.checkbox("📡 Enviar Alertas AWS SNS", value=True)

        talhoes = listar_talhoes()
        id_talhao_iot = 1
        if talhoes:
            nomes   = {t["NOME"]: t["ID_TALHAO"] for t in talhoes}
            escolha = st.selectbox("Talhão monitorado", list(nomes.keys()))
            id_talhao_iot = nomes[escolha]

        if "sensor_iot" not in st.session_state:
            st.session_state.sensor_iot  = SensorTomateIoT()
            st.session_state.hist_iot    = pd.DataFrame(
                columns=["Ciclo","UMIDADE_SOLO","PH_CALCULADO","N","P","K","STATUS_BOMBA","FERTIRRIGACAO"]
            )

        if st.button("🔄 Resetar Histórico"):
            st.session_state.hist_iot = pd.DataFrame(
                columns=["Ciclo","UMIDADE_SOLO","PH_CALCULADO","N","P","K","STATUS_BOMBA","FERTIRRIGACAO"]
            )
            st.rerun()

        ph_kpi = st.empty()
        g_col, t_col = st.columns([1.2, 1])
        g_placeholder = g_col.empty()
        t_placeholder = t_col.empty()
        diag = st.empty()

        ciclo = len(st.session_state.hist_iot)

        while ativar:
            ciclo += 1
            n_s = 1 if btn_n else 0
            p_s = 1 if btn_p else 0
            k_s = 1 if btn_k else 0

            dados = st.session_state.sensor_iot.ler_sensores_ao_vivo(n_s, p_s, k_s)
            u, ph = dados["UMIDADE_SOLO"], dados["PH_CALCULADO"]

            nova = pd.DataFrame([{
                "Ciclo":         ciclo,
                "UMIDADE_SOLO":  u,
                "PH_CALCULADO":  ph,
                "N":             "DEFICIENTE" if n_s else "OK",
                "P":             "DEFICIENTE" if p_s else "OK",
                "K":             "DEFICIENTE" if k_s else "OK",
                "STATUS_BOMBA":  dados["STATUS_BOMBA"],
                "FERTIRRIGACAO": "SIM" if dados["FERTIRRIGACAO"] else "NÃO",
            }])
            st.session_state.hist_iot = pd.concat(
                [st.session_state.hist_iot, nova], ignore_index=True
            )
            df_show = st.session_state.hist_iot.tail(20)

            # KPIs
            with ph_kpi.container():
                k1, k2, k3, k4 = st.columns(4)
                k1.metric("📡 Umidade", f"{u}%",
                          delta=f"{u - 60:.1f}% do mínimo")
                k2.metric("🧪 pH", f"{ph}")
                k3.metric("🔴 Bomba", dados["STATUS_BOMBA"])
                k4.metric("💉 Fertirrigação", "SIM" if dados["FERTIRRIGACAO"] else "NÃO")

            # Gráfico
            with g_placeholder.container():
                st.markdown("#### Telemetria em Tempo Real")
                st.line_chart(df_show.set_index("Ciclo")[["UMIDADE_SOLO","PH_CALCULADO"]],
                              height=220)

            # Tabela
            with t_placeholder.container():
                st.markdown("#### Stream de Dados")
                st.dataframe(df_show.sort_values("Ciclo", ascending=False),
                             use_container_width=True, height=220)

            # Diagnóstico
            with diag.container():
                st.markdown("#### 🧠 Diagnóstico Agronômico")
                c1, c2 = st.columns(2)
                if u < 60:
                    c1.error(f"🚨 Bomba LIGADA — Umidade crítica {u}%")
                else:
                    c1.success(f"✅ Bomba DESLIGADA — Umidade ok {u}%")

                alertas_npk = [x for x, v in [("N",n_s),("P",p_s),("K",k_s)] if v]
                if alertas_npk:
                    c2.warning(f"⚠️ Deficiência de: {', '.join(alertas_npk)}")
                elif not (5.5 <= ph <= 6.8):
                    c2.warning(f"⚠️ pH {ph} fora do ideal (5.5–6.8)")
                else:
                    c2.success("✅ NPK e pH dentro dos limites ideais")

            # Alerta SNS
            if enviar_sns and (u < 60 or alertas_npk or not (5.5 <= ph <= 6.8)):
                verificar_e_alertar_leitura(dados, talhao=talhao_global)

            time.sleep(freq)

    except Exception as e:
        st.error(f"Erro na Fase 3: {e}")
        st.code("Execute: python scripts/fase3_iot_simulador.py")


# ─────────────────────────────────────────────────────────
#  PÁGINA: FASE 4
# ─────────────────────────────────────────────────────────
elif pagina == "4️⃣ Fase 4 — Machine Learning":
    st.subheader("4️⃣ Fase 4 — Predições com Scikit-Learn")

    m_irrig, m_rend, modelos_ok = _carregar_modelos()

    if not modelos_ok:
        st.warning("⚠️ Modelos não encontrados. Clique abaixo para treinar.")
        if st.button("🤖 Treinar Modelos Agora"):
            with st.spinner("Treinando..."):
                try:
                    from scripts.fase4_train_model import treinar_e_salvar
                    treinar_e_salvar()
                    _carregar_modelos.clear()
                    st.success("✅ Modelos treinados! Recarregue a página.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Erro: {e}")
    else:
        st.success("✅ Modelos carregados em memória.")

        col_inp, col_res = st.columns(2)
        with col_inp:
            st.markdown("#### 🎛️ Parâmetros de Entrada")
            umidade_ml = st.slider("Umidade do Solo (%)", 25.0, 90.0, 65.0)
            ph_ml      = st.slider("pH do Solo", 3.5, 7.5, 6.2)
            n_ml = st.checkbox("Deficiência de N")
            p_ml = st.checkbox("Deficiência de P")
            k_ml = st.checkbox("Deficiência de K")

        with col_res:
            st.markdown("#### 📈 Predições da IA")
            inp_irrig = np.array([[umidade_ml, ph_ml]])
            inp_rend  = np.array([[umidade_ml, ph_ml,
                                   int(n_ml), int(p_ml), int(k_ml)]])
            pred_irrig = max(0.0, m_irrig.predict(inp_irrig)[0])
            pred_rend  = min(100.0, max(0.0, m_rend.predict(inp_rend)[0]))

            st.metric("💧 Volume de Irrigação", f"{pred_irrig:.2f} L/m²")
            st.metric("📊 Rendimento Estimado", f"{pred_rend:.1f}%")

            # Gauge visual simples
            nivel_rend = int(pred_rend)
            cor = "🟢" if nivel_rend > 70 else ("🟡" if nivel_rend > 40 else "🔴")
            st.progress(nivel_rend, text=f"{cor} Produtividade: {nivel_rend}%")

        st.markdown("---")
        st.markdown("#### 📉 Análise de Sensibilidade — Impacto da Umidade no Rendimento")
        x_range = np.linspace(25, 90, 100)
        y_range = [
            min(100, max(0, m_rend.predict(
                np.array([[x, ph_ml, int(n_ml), int(p_ml), int(k_ml)]])
            )[0]))
            for x in x_range
        ]
        df_sens = pd.DataFrame({"Umidade (%)": x_range, "Rendimento Estimado (%)": y_range})
        st.line_chart(df_sens.set_index("Umidade (%)"), height=220)


# ─────────────────────────────────────────────────────────
#  PÁGINA: FASE 6
# ─────────────────────────────────────────────────────────
elif pagina == "6️⃣ Fase 6 — Visão Computacional":
    st.subheader("6️⃣ Fase 6 — Visão Computacional (Análise de Saúde da Plantação)")

    try:
        from scripts.fase6_visao_computacional import (
            classificar_imagem_sintetica, processar_pasta,
            CLASSES, ACOES_RECOMENDADAS,
        )
        from scripts.fase5_alertas_aws import alerta_visao_computacional

        tab_sintetico, tab_arquivo, tab_pasta = st.tabs(
            ["🧪 Simulação Sintética", "📁 Imagem Real", "📂 Processar Pasta"]
        )

        with tab_sintetico:
            st.markdown("#### Classificador Sintético — Escolha um Cenário")
            cenario = st.selectbox(
                "Cenário de simulação",
                ["saudavel", "praga", "doenca", "crescimento_irregular"],
                format_func=lambda x: x.replace("_", " ").upper(),
            )
            if st.button("🔬 Classificar"):
                with st.spinner("Analisando..."):
                    res = classificar_imagem_sintetica(cenario, f"simulado_{cenario}.jpg")

                icons = {"SAUDAVEL": "✅", "PRAGA": "🔴",
                         "DOENCA": "🟡", "CRESCIMENTO_IRREGULAR": "🔵"}
                icon  = icons.get(res["classe"], "❓")
                st.markdown(f"### {icon} Resultado: **{res['classe']}**")
                c1, c2, c3 = st.columns(3)
                c1.metric("Confiança", f"{res['confianca']*100:.1f}%")
                c2.metric("R médio", f"{res['rgb_medios']['R']}")
                c3.metric("G médio", f"{res['rgb_medios']['G']}")

                if res["alerta"]:
                    st.error(f"🚨 **Ação Recomendada:** {res['acao']}")
                    if st.button("📡 Enviar Alerta SNS (Fase 5)"):
                        alerta_visao_computacional(
                            res["classe"], res["confianca"],
                            res["acao"], talhao_global,
                        )
                        st.success("Alerta enviado!")
                else:
                    st.success(res["acao"])

        with tab_arquivo:
            st.markdown("#### Upload de Imagem Real para Análise")
            arquivo = st.file_uploader("Envie uma foto da plantação",
                                       type=["jpg", "jpeg", "png"])
            if arquivo:
                import tempfile
                st.image(arquivo, width=300)
                with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                    tmp.write(arquivo.read())
                    tmp_path = tmp.name
                try:
                    from scripts.fase6_visao_computacional import classificar_imagem_real
                    res = classificar_imagem_real(tmp_path)
                    st.markdown(f"**Resultado:** {res['classe']} (conf={res['confianca']})")
                    st.info(res["acao"])
                except Exception as e:
                    st.error(f"Erro ao classificar: {e}")

        with tab_pasta:
            st.markdown("#### Processar Múltiplas Imagens")
            pasta_img = st.text_input("Caminho da pasta", value="assets/imagens_lavoura")
            if st.button("🔍 Processar Pasta"):
                with st.spinner("Processando imagens..."):
                    resultados = processar_pasta(pasta_img)
                df_res = pd.DataFrame(resultados)
                st.dataframe(df_res[["origem","classe","confianca","timestamp"]],
                             use_container_width=True)
                alertas = [r for r in resultados if r["alerta"]]
                if alertas:
                    st.warning(f"⚠️ {len(alertas)} imagem(ns) com problemas detectados!")

    except Exception as e:
        st.error(f"Erro na Fase 6: {e}")
        st.code("Execute: python scripts/fase6_visao_computacional.py")


# ─────────────────────────────────────────────────────────
#  PÁGINA: FASE 5 — ALERTAS AWS SNS
# ─────────────────────────────────────────────────────────
elif pagina == "📡 Fase 5 — Alertas AWS SNS":
    st.subheader("📡 Fase 5 — Serviço de Mensageria AWS SNS")

    try:
        from scripts.fase5_alertas_aws import (
            alerta_umidade, alerta_ph, alerta_npk,
            alerta_visao_computacional, MODO_SIMULADO,
        )

        if MODO_SIMULADO:
            st.info(
                "ℹ️ **Modo Simulado ativo.** Para usar o SNS real, defina as variáveis:\n"
                "`AWS_REGION`, `SNS_TOPIC_ARN`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`"
            )
        else:
            st.success("✅ AWS SNS conectado!")

        st.markdown("---")
        st.markdown("#### 🧪 Disparar Alerta Manual")

        tipo_alerta = st.selectbox("Tipo de Alerta", [
            "💧 Umidade Baixa",
            "🧪 pH Fora do Ideal",
            "🌱 Deficiência NPK",
            "🌿 Visão Computacional",
        ])

        col_conf, col_btn = st.columns([3, 1])

        with col_conf:
            if "Umidade" in tipo_alerta:
                val = st.slider("Umidade (%)", 20.0, 60.0, 42.0)
                irrigl = st.number_input("Volume de irrigação (L/m²)", value=12.5)
            elif "pH" in tipo_alerta:
                val = st.slider("pH medido", 3.0, 7.5, 4.8)
            elif "NPK" in tipo_alerta:
                def_npk = st.multiselect("Nutrientes deficientes", ["N", "P", "K"], default=["N"])
            else:
                classe_visao = st.selectbox("Diagnóstico",
                                            ["PRAGA", "DOENCA", "CRESCIMENTO_IRREGULAR"])
                conf_visao   = st.slider("Confiança (%)", 70, 99, 91) / 100

        with col_btn:
            st.markdown("<br><br>", unsafe_allow_html=True)
            if st.button("📤 Enviar Alerta"):
                with st.spinner("Enviando..."):
                    if "Umidade" in tipo_alerta:
                        res = alerta_umidade(val, irrigl, talhao_global)
                    elif "pH" in tipo_alerta:
                        res = alerta_ph(val, talhao_global)
                    elif "NPK" in tipo_alerta:
                        res = alerta_npk(def_npk, talhao_global)
                    else:
                        acao = ACOES_RECOMENDADAS if False else (
                            "🚨 Aplicar inseticida seletivo." if classe_visao == "PRAGA"
                            else "⚠️ Aplicar fungicida preventivo."
                        )
                        res = alerta_visao_computacional(
                            classe_visao, conf_visao, acao, talhao_global
                        )

                status = res.get("status", "")
                if "SIMULADO" in status:
                    st.info(f"📧 [Simulado] Alerta gerado com sucesso.\n\n```\n{res['mensagem']}\n```")
                elif "ENVIADO" in status:
                    st.success(f"✅ Alerta enviado via SNS! MessageId: {res.get('message_id')}")
                else:
                    st.error(f"Erro: {status}")

        # Arquitetura AWS
        st.markdown("---")
        st.markdown("#### ☁️ Arquitetura AWS (Fase 5)")
        st.markdown("""
        ```
        FarmTech Dashboard
              │
              ▼
        AWS SNS Topic: farmtech-alertas
          ├── Subscription: Email → funcionarios@fazenda.com.br
          └── Subscription: SMS  → +5511XXXXXXXXX
        
        Gatilhos configurados:
          • Umidade < 60%        → ALERTA CRÍTICO
          • pH < 5.5 ou > 6.8   → ALERTA QUÍMICO
          • N, P ou K deficiente → ALERTA NUTRICIONAL
          • Visão: Praga/Doença  → ALERTA VISUAL
        ```
        """)

        col_a, col_b = st.columns(2)
        col_a.image("/mnt/user-data/uploads/aws_sao_paulo.png",
                    caption="AWS — Região São Paulo", use_container_width=True)
        col_b.image("/mnt/user-data/uploads/aws_virginia.png",
                    caption="AWS — Região Virginia", use_container_width=True)

    except Exception as e:
        st.error(f"Erro na Fase 5: {e}")
