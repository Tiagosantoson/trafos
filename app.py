import streamlit as st
import pandas as pd
import os
from datetime import datetime

# --- ESCONDER MENU DO STREAMLIT ---
st.set_page_config(page_title="Sistema de Trafos", layout="wide")
st.markdown("""
<style>
#MainMenu {visibility: hidden;}
header {visibility: hidden;}
footer {visibility: hidden;}
.stDeployButton {display:none;}
div[data-testid="stToolbar"] {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# --- LOGIN ---
if "logado" not in st.session_state:
    st.session_state.logado = False

if not st.session_state.logado:
    st.title("🔌 Sistema de Trafos")
    st.subheader("Login")
    usuario = st.text_input("Usuário")
    senha = st.text_input("Senha", type="password")
    if st.button("Entrar"):
        if usuario == "admin" and senha == "1234":
            st.session_state.logado = True
            st.rerun()
        else:
            st.error("Usuário ou senha errados!")
    st.stop()

# --- BANCO DE DADOS (CSV) ---
def carregar(nome, colunas):
    if not os.path.exists(nome):
        pd.DataFrame(columns=colunas).to_csv(nome, index=False)
    return pd.read_csv(nome)

def salvar(nome, df):
    df.to_csv(nome, index=False)

# --- MENU LATERAL ---
st.sidebar.title("Menu")
pagina = st.sidebar.selectbox("Ir para:", ["Dashboard", "Trafos", "Funcionários", "Ensaios", "Relatórios"])
if st.sidebar.button("Sair"):
    st.session_state.logado = False
    st.rerun()

# --- PÁGINA FUNCIONÁRIOS ---
if pagina == "Funcionários":
    st.title("👷 Funcionários")
    df = carregar("funcionarios.csv", ["Nome", "Cargo", "Telefone", "Data Cadastro"])

    st.subheader("Cadastrar Funcionário")
    with st.form("cad_func"):
        nome = st.text_input("Nome")
        cargo = st.text_input("Cargo")
        telefone = st.text_input("Telefone / WhatsApp")
        enviar = st.form_submit_button("Cadastrar")
        if enviar:
            if nome == "":
                st.warning("Preencha o nome!")
            else:
                novo = pd.DataFrame([[nome, cargo, telefone, datetime.now().strftime("%d/%m/%Y")]], columns=df.columns)
                df = pd.concat([df, novo], ignore_index=True)
                salvar("funcionarios.csv", df)
                st.success(f"Funcionário {nome} cadastrado!")
                st.rerun()

    st.divider()
    st.subheader("Lista de Funcionários")
    st.dataframe(df, use_container_width=True)

    # --- BOTÃO EXCLUIR ---
    st.divider()
    st.subheader("🗑️ Excluir Funcionário")
    if len(df) == 0:
        st.info("Nenhum funcionário para excluir.")
    else:
        func_excluir = st.selectbox("Escolha quem excluir:", df["Nome"].tolist())
        confirmar = st.checkbox(f"Confirmo que quero excluir {func_excluir}")
        if st.button("Excluir Funcionário", type="primary"):
            if confirmar:
                df = df[df["Nome"] != func_excluir]
                salvar("funcionarios.csv", df)
                st.success(f"{func_excluir} excluído!")
                st.rerun()
            else:
                st.warning("Marque a caixinha de confirmação para excluir!")

# --- OUTRAS PÁGINAS (SIMPLIFICADO) ---
elif pagina == "Dashboard":
    st.title("📊 Dashboard")
    st.info("Bem-vindo ao Sistema de Trafos!")

elif pagina == "Trafos":
    st.title("⚡ Trafos")
    df = carregar("trafos.csv", ["Tipo", "Potência", "Impedância", "Tensão", "Data"])
    with st.form("cad_trafo"):
        tipo = st.text_input("Tipo")
        potencia = st.text_input("Potência")
        impedancia = st.text_input("Impedância")
        tensao = st.text_input("Tensão")
        if st.form_submit_button("Cadastrar Trafo"):
            novo = pd.DataFrame([[tipo, potencia, impedancia, tensao, datetime.now().strftime("%d/%m/%Y")]], columns=df.columns)
            df = pd.concat([df, novo], ignore_index=True)
            salvar("trafos.csv", df)
            st.success("Trafo cadastrado!")
            st.rerun()
    st.dataframe(df, use_container_width=True)

elif pagina == "Ensaios":
    st.title("🧪 Ensaios")
    st.info("Página de ensaios - em breve com seus campos originais")

elif pagina == "Relatórios":
    st.title("📄 Relatórios")
    st.info("Página de relatórios PDF")