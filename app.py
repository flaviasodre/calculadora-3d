import streamlit as st
import json
import os

# ===============================
# CONFIGURAÇÃO INICIAL
# ===============================
st.set_page_config(page_title="Calculadora 3D", layout="centered")

FILAMENTOS_FILE = "filamentos.json"

# ===============================
# FUNÇÕES AUXILIARES
# ===============================
def carregar_filamentos():
    if os.path.exists(FILAMENTOS_FILE):
        with open(FILAMENTOS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def salvar_filamentos(dados):
    with open(FILAMENTOS_FILE, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)

# ===============================
# SESSION STATE
# ===============================
if "filamentos" not in st.session_state:
    st.session_state.filamentos = carregar_filamentos()

if "resultado_calculo" not in st.session_state:
    st.session_state.resultado_calculo = None

# Compatibilidade com filamentos antigos
for nome in st.session_state.filamentos:
    st.session_state.filamentos[nome].setdefault("usos", 0)
    st.session_state.filamentos[nome].setdefault("estoque_g", 0)

# ===============================
# TÍTULO
# ===============================
st.title("🧮 Calculadora de Custos – Impressão 3D")

# ===============================
# BLOCO 1 — FILAMENTOS / ESTOQUE
# ===============================
st.header("🧵 Filamentos (estoque)")

with st.expander("➕ Cadastrar novo filamento"):
    nome = st.text_input("Nome do filamento")
    preco_kg = st.number_input("Preço por kg (R$)", min_value=0.0)
    estoque = st.number_input("Estoque inicial (g)", min_value=0)

    if st.button("Salvar filamento"):
        if nome:
            st.session_state.filamentos[nome] = {
                "preco_kg": preco_kg,
                "estoque_g": estoque,
                "usos": 0
            }
            salvar_filamentos(st.session_state.filamentos)
            st.success("Filamento cadastrado com sucesso!")

# Lista de filamentos
if st.session_state.filamentos:
    st.subheader("📦 Filamentos cadastrados")
    for nome, dados in st.session_state.filamentos.items():
        st.write(
            f"🧵 **{nome}** | "
            f"R$ {dados['preco_kg']}/kg | "
            f"Estoque: {dados['estoque_g']} g | "
            f"Usos: {dados['usos']}"
        )

# ===============================
# BLOCO 2 — CUSTOS FIXOS
# ===============================
st.header("⚙️ Custos Fixos")

custo_kw_h = st.number_input("Custo kWh (R$)", value=0.85)
consumo_kw_hora = st.number_input("Consumo da impressora (kW/h)", value=0.35)
custo_fixo_por_peca = st.number_input("Custo fixo por peça (R$)", value=2.0)

# ===============================
# BLOCO 3 — MARKUP
# ===============================
st.header("💰 Markup")

markup_consumidor = st.number_input("Markup consumidor (%)", value=100.0)
markup_lojista = st.number_input("Markup lojista (%)", value=60.0)

# ===============================
# BLOCO 4 — CÁLCULO DA PEÇA
# ===============================
st.header("🧮 Calcular peça")

if st.session_state.filamentos:
    filamento = st.selectbox(
        "Filamento utilizado",
        list(st.session_state.filamentos.keys()),
        key="filamento_calc"
    )

    gramas = st.number_input("Quantidade utilizada (g)", min_value=1)
    tempo_horas = st.number_input("Tempo de impressão (horas)", min_value=0.1, step=0.1)

    fil = st.session_state.filamentos[filamento]

    # ===============================
    # BOTÃO 1 — SIMULAR
    # ===============================
    if st.button("🧮 Calcular custo (simulação)"):
        custo_filamento = (fil["preco_kg"] / 1000) * gramas
        custo_energia = tempo_horas * consumo_kw_hora * custo_kw_h
        custo_total = custo_filamento + custo_energia + custo_fixo_por_peca

        preco_consumidor = custo_total * (1 + markup_consumidor / 100)
        preco_lojista = custo_total * (1 + markup_lojista / 100)

        st.session_state.resultado_calculo = {
            "filamento": filamento,
            "gramas": gramas,
            "tempo": tempo_horas,
            "custo_filamento": custo_filamento,
            "custo_energia": custo_energia,
            "custo_total": custo_total,
            "preco_consumidor": preco_consumidor,
            "preco_lojista": preco_lojista,
            "lucro_consumidor": preco_consumidor - custo_total,
            "lucro_lojista": preco_lojista - custo_total
        }

# ===============================
# BLOCO 5 — RESULTADO
# ===============================
if st.session_state.resultado_calculo:
    r = st.session_state.resultado_calculo

    st.subheader("📊 Resultado da simulação")

    st.write(f"🧵 Filamento: **{r['filamento']}**")
    st.write(f"⚖️ Gramas: {r['gramas']} g")
    st.write(f"🔌 Energia: R$ {r['custo_energia']:.2f}")
    st.write(f"🧮 Custo total: **R$ {r['custo_total']:.2f}**")

    st.markdown("### 💰 Preços")
    st.write(f"Consumidor final: **R$ {r['preco_consumidor']:.2f}**")
    st.write(f"Lojista: **R$ {r['preco_lojista']:.2f}**")

    st.markdown("### 📈 Lucro")
    st.write(f"Consumidor: R$ {r['lucro_consumidor']:.2f}")
    st.write(f"Lojista: R$ {r['lucro_lojista']:.2f}")

    # ===============================
    # BOTÃO 2 — CONFIRMAR PRODUÇÃO
    # ===============================
    if st.button("🏭 Confirmar produção"):
        fil = st.session_state.filamentos[r["filamento"]]

        if r["gramas"] > fil["estoque_g"]:
            st.error("Estoque insuficiente para confirmar a produção.")
        else:
            fil["estoque_g"] -= r["gramas"]
            fil["usos"] += 1
            salvar_filamentos(st.session_state.filamentos)

            st.success(
                f"Produção confirmada! Estoque restante: {fil['estoque_g']} g"
            )

            st.session_state.resultado_calculo = None

