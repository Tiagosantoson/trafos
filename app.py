import streamlit as st
import pandas as pd
import os
from datetime import datetime, timedelta
import io

st.set_page_config(page_title="Sistema de Trafos - Equatorial", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #F2F4F7; }
section[data-testid="stSidebar"] { background-color: #0B2A4A !important; }
section[data-testid="stSidebar"] * { color: white !important; }
div[data-testid="metric-container"] { background: white; border-radius: 12px; padding: 12px; border-left: 6px solid #0B2A4A; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
.card-azul { background: #0B2A4A; color: white; border-radius: 12px; padding: 16px; text-align: center; }
.card-verde { background: #1E9E62; color: white; border-radius: 12px; padding: 16px; text-align: center; }
.card-vermelho { background: #D32F2F; color: white; border-radius: 12px; padding: 16px; text-align: center; }
.card-laranja { background: #F29900; color: white; border-radius: 12px; padding: 16px; text-align: center; }
</style>
""", unsafe_allow_html=True)

USUARIOS = {
    "admin": {"senha": "admin123", "role": "admin", "nome": "Administrativo"},
    "carlos.tecnico": {"senha": "123", "role": "tecnico", "nome": "Carlos"},
    "joao": {"senha": "123", "role": "eletricista", "nome": "Joao"},
    "pedro": {"senha": "123", "role": "eletricista", "nome": "Pedro"},
    "marcos": {"senha": "123", "role": "eletricista", "nome": "Marcos"},
}
ARQUIVO = "trafos_db.csv"
FAIXA_ADEQUADA = 15.0

COLUNAS = ["Data_Cadastro","Usuario_Logado","Eletricista","Parceiro","Dupla","Tecnico_Responsavel",
"Codigo_Trafo","Requerida","Injetada","Perda_Inic_kWh","Perda_Inicial_Pct","Referencia",
"Inclusoes_Qtd","Exclusoes_Qtd","Cod100_Qtd","Cod200_Qtd","Cod300_Qtd",
"Decrem_Exclusoes","Increm_Inclusoes","Increm_Cod100","Increm_Cod200","Increm_Cod300","Incremento_IP",
"Perda_Projetada_kWh","Perda_Projetada_Pct","Parecer",
"Data_Retorno_Previsto","Status_Retorno","Cor_Retorno",
"Requerida_Atual","Perda_Atual_kWh","Perda_Atual_Pct","Evolucao_Pct","Status_Evolucao","Observacao_Retorno","Data_Retorno_Real"]

def carregar():
    if os.path.exists(ARQUIVO):
        df = pd.read_csv(ARQUIVO)
        for c in COLUNAS:
            if c not in df.columns:
                df[c] = None
        return df
    return pd.DataFrame(columns=COLUNAS)

def salvar(df):
    df.to_csv(ARQUIVO, index=False)

def status_cor(data_previsto_str, ja_fez):
    if ja_fez:
        return "CONCLUIDO", "VERDE"
    try:
        prev = pd.to_datetime(data_previsto_str)
    except:
        return "EM ANALISE", "AZUL CLARO"
    hoje = pd.to_datetime(datetime.now().date())
    dias = (prev - hoje).days
    if dias < 0:
        return "VENCIDO", "VERMELHO"
    if dias <= 7:
        return "VENCENDO", "LARANJA"
    return "EM ANALISE", "AZUL CLARO"

def atualizar_status(df):
    for i, r in df.iterrows():
        fez = pd.notna(r.get("Perda_Atual_kWh")) and str(r.get("Perda_Atual_kWh")) != "" and str(r.get("Perda_Atual_kWh")) != "nan"
        s, cor = status_cor(r.get("Data_Retorno_Previsto"), fez)
        df.at[i, "Status_Retorno"] = s
        df.at[i, "Cor_Retorno"] = cor
    return df

if "logado" not in st.session_state:
    st.session_state.logado = False
if not st.session_state.logado:
    st.title("Sistema de Trafos - Login")
    usuario = st.text_input("Usuario")
    senha = st.text_input("Senha", type="password")
    if st.button("Entrar"):
        if usuario in USUARIOS and USUARIOS[usuario]["senha"] == senha:
            st.session_state.logado = True
            st.session_state.usuario = usuario
            st.session_state.nome = USUARIOS[usuario]["nome"]
            st.session_state.role = USUARIOS[usuario]["role"]
            st.rerun()
        else:
            st.error("Usuario ou senha invalidos")
    st.stop()

df = atualizar_status(carregar())
lista_eletricistas = [v["nome"] for k, v in USUARIOS.items() if v["role"] == "eletricista"]
lista_tecnicos = [v["nome"] for k, v in USUARIOS.items() if v["role"] == "tecnico"]
role = st.session_state.role
nome = st.session_state.nome

with st.sidebar:
    st.write(f"Bem-vindo, {nome}")
    st.write(f"Perfil: {role}")
    menu = st.radio("Menu", ["Inicio", "Cadastrar Trafo", "Meu Acompanhamento", "Retorno 2 Meses", "Graficos", "Ranking do Mes", "Painel Admin (so admin)"])
    if st.button("Sair"):
        st.session_state.logado = False
        st.rerun()

if menu == "Inicio":
    st.title(f"Bem-vindo, {nome}!")
    if role == "eletricista":
        base = df[df["Eletricista"] == nome]
    else:
        base = df
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Trafos Total", len(base))
    c2.metric("Em Analise", len(base[base["Cor_Retorno"] == "AZUL CLARO"]))
    c3.metric("Vencendo", len(base[base["Cor_Retorno"] == "LARANJA"]))
    c4.metric("Vencidos", len(base[base["Cor_Retorno"] == "VERMELHO"]))
    st.info("Azul claro: em analise. Laranja: faltam 7 dias ou menos. Vermelho: vencido. Verde: retorno feito.")
    if role == "tecnico":
        st.subheader("Para cobrar hoje - Trafos vermelhos")
        st.dataframe(base[base["Cor_Retorno"] == "VERMELHO"][["Codigo_Trafo", "Eletricista", "Dupla", "Data_Retorno_Previsto", "Status_Retorno"]], use_container_width=True)
    if role == "eletricista":
        st.subheader("Seus trafos para retornar")
        st.dataframe(base[["Codigo_Trafo", "Data_Retorno_Previsto", "Cor_Retorno", "Status_Retorno", "Perda_Projetada_Pct"]], use_container_width=True)

elif menu == "Cadastrar Trafo":
    st.title("Cadastrar Trafo Novo")
    with st.form("form_trafo"):
        col1, col2, col3 = st.columns(3)
        with col1:
            parceiro = st.selectbox("Parceiro hoje", lista_eletricistas)
            tecnico = st.selectbox("Tecnico Responsavel", lista_tecnicos)
            codigo = st.text_input("INST. FISCAL / Codigo do Trafo")
            referencia = st.text_input("Referencia (ex: OUTUBRO)", value=datetime.now().strftime("%B").upper())
        with col2:
            requerida = st.number_input("REQUERIDA (kWh)", min_value=0.0)
            injetada = st.number_input("INJETADA (kWh)", min_value=0.0)
            perda_inic = st.number_input("PERDA INIC. (kWh)", min_value=0.0)
            inc_qtd = st.number_input("INCLUSOES Qtd clientes", min_value=0, step=1)
            exc_qtd = st.number_input("EXCLUSOES Qtd clientes", min_value=0, step=1)
            cod100 = st.number_input("COD. 100 Qtd notas", min_value=0, step=1)
            cod200 = st.number_input("COD. 200 Qtd notas", min_value=0, step=1)
            cod300 = st.number_input("COD. 300 Qtd notas", min_value=0, step=1)
        with col3:
            dec_ex = st.number_input("Decrem. exclusoes (kWh)", min_value=0.0)
            inc_in = st.number_input("Increm. Inclusoes (kWh)", min_value=0.0)
            inc_c100 = st.number_input("Increm. Cod. 100 (kWh)", min_value=0.0)
            inc_c200 = st.number_input("Increm. Cod. 200 (kWh)", min_value=0.0)
            inc_c300 = st.number_input("Increm. Cod. 300 (kWh)", min_value=0.0)
            inc_ip = st.number_input("INCREMENTO IP (kWh)", min_value=0.0)
        parecer = st.text_area("Parecer")
        enviar = st.form_submit_button("Salvar Trafo")
        if enviar:
            if not codigo:
                st.error("Informe o codigo do trafo")
            else:
                perda_inic_pct = (perda_inic / requerida * 100) if requerida else 0
                perda_proj = perda_inic - inc_in - inc_c100 - inc_c200 - inc_c300 - inc_ip
                if exc_qtd >= 10:
                    perda_proj = perda_proj + dec_ex
                else:
                    perda_proj = perda_proj - dec_ex
                perda_proj_pct = (perda_proj / requerida * 100) if requerida else 0
                dupla_nomes = sorted([nome, parceiro])
                dupla = f"{dupla_nomes[0]} + {dupla_nomes[1]}" if parceiro != nome else nome
                hoje = datetime.now()
                prev = hoje + timedelta(days=60)
                novo = {"Data_Cadastro": hoje.strftime("%Y-%m-%d %H:%M"), "Usuario_Logado": st.session_state.usuario, "Eletricista": nome, "Parceiro": parceiro, "Dupla": dupla, "Tecnico_Responsavel": tecnico, "Codigo_Trafo": codigo, "Requerida": requerida, "Injetada": injetada, "Perda_Inic_kWh": perda_inic, "Perda_Inicial_Pct": round(perda_inic_pct, 2), "Referencia": referencia, "Inclusoes_Qtd": inc_qtd, "Exclusoes_Qtd": exc_qtd, "Cod100_Qtd": cod100, "Cod200_Qtd": cod200, "Cod300_Qtd": cod300, "Decrem_Exclusoes": dec_ex, "Increm_Inclusoes": inc_in, "Increm_Cod100": inc_c100, "Increm_Cod200": inc_c200, "Increm_Cod300": inc_c300, "Incremento_IP": inc_ip, "Perda_Projetada_kWh": round(perda_proj, 2), "Perda_Projetada_Pct": round(perda_proj_pct, 2), "Parecer": parecer, "Data_Retorno_Previsto": prev.strftime("%Y-%m-%d"), "Status_Retorno": "EM ANALISE", "Cor_Retorno": "AZUL CLARO", "Requerida_Atual": None, "Perda_Atual_kWh": None, "Perda_Atual_Pct": None, "Evolucao_Pct": None, "Status_Evolucao": None, "Observacao_Retorno": None, "Data_Retorno_Real": None}
                df = pd.concat([df, pd.DataFrame([novo])], ignore_index=True)
                salvar(df)
                st.success(f"Trafo {codigo} salvo! Perda Projetada: {perda_proj_pct:.2f}% | Retorno previsto: {prev.strftime('%d/%m/%Y')}")
                st.balloons()

elif menu == "Meu Acompanhamento":
    st.title("Meu Acompanhamento")
    if role == "eletricista":
        base = df[df["Eletricista"] == nome]
    elif role == "tecnico":
        base = df
        f = st.selectbox("Filtrar por Tecnico", ["Todos"] + lista_tecnicos)
        if f != "Todos":
            base = base[base["Tecnico_Responsavel"] == f]
    else:
        base = df
    filtro_cor = st.selectbox("Filtrar por cor do retorno", ["Todas", "AZUL CLARO", "LARANJA", "VERMELHO", "VERDE"])
    if filtro_cor != "Todas":
        base = base[base["Cor_Retorno"] == filtro_cor]
    st.dataframe(base.sort_values("Data_Cadastro", ascending=False), use_container_width=True)
    st.download_button("Baixar Excel", base.to_csv(index=False).encode("utf-8"), "trafos.csv")

elif menu == "Retorno 2 Meses":
    st.title("Retorno 2 Meses - Opcao A")
    st.info("Preencha so Requerida Atual, Perda Atual e Observacao. O sistema calcula a % nova e a evolucao.")
    pode_preencher = role in ["eletricista", "admin"]
    if role == "tecnico":
        st.warning("Tecnico nao preenche retorno. Voce so acompanha e cobra o eletricista.")
    if role == "eletricista":
        base = df[df["Eletricista"] == nome]
    else:
        base = df
    base = base[base["Status_Retorno"] != "CONCLUIDO"]
    if base.empty:
        st.success("Nenhum retorno pendente.")
    else:
        for i, r in base.iterrows():
            with st.expander(f"{r['Codigo_Trafo']} - {r['Eletricista']} - Previsto {r['Data_Retorno_Previsto']} - {r['Cor_Retorno']}"):
                st.write(f"Perda Inicial: {r['Perda_Inicial_Pct']}% | Perda Projetada: {r['Perda_Projetada_Pct']}% | Dupla: {r['Dupla']}")
                if pode_preencher:
                    req_atual = st.number_input(f"Requerida Atual - {r['Codigo_Trafo']}", min_value=0.0, key=f"req{i}")
                    perda_atual = st.number_input(f"Perda Atual kWh - {r['Codigo_Trafo']}", min_value=0.0, key=f"per{i}")
                    obs = st.text_input(f"Observacao - {r['Codigo_Trafo']}", key=f"obs{i}")
                    if st.button(f"Salvar retorno - {r['Codigo_Trafo']}", key=f"btn{i}"):
                        pct_atual = (perda_atual / req_atual * 100) if req_atual else 0
                        evolucao = float(r["Perda_Projetada_Pct"] or 0) - pct_atual
                        if evolucao > 0.1:
                            status_ev = "EVOLUIU"
                        elif evolucao < -0.1:
                            status_ev = "PIOROU"
                        else:
                            status_ev = "SEM EVOLUCAO"
                        df.at[i, "Requerida_Atual"] = req_atual
                        df.at[i, "Perda_Atual_kWh"] = perda_atual
                        df.at[i, "Perda_Atual_Pct"] = round(pct_atual, 2)
                        df.at[i, "Evolucao_Pct"] = round(evolucao, 2)
                        df.at[i, "Status_Evolucao"] = status_ev
                        df.at[i, "Observacao_Retorno"] = obs
                        df.at[i, "Data_Retorno_Real"] = datetime.now().strftime("%Y-%m-%d")
                        df.at[i, "Status_Retorno"] = "CONCLUIDO"
                        df.at[i, "Cor_Retorno"] = "VERDE"
                        salvar(df)
                        st.success(f"Retorno salvo! Perda Atual: {pct_atual:.2f}% | Evolucao: {evolucao:.2f}% | {status_ev}")
                        st.rerun()
                else:
                    st.write("Aguardando eletricista ou admin preencher.")

elif menu == "Graficos":
    st.title("Graficos - Painel para Apresentacao")
    if df.empty:
        st.warning("Ainda nao ha dados")
        st.stop()
    total = len(df)
    inc = df["Inclusoes_Qtd"].fillna(0).sum()
    exc = df["Exclusoes_Qtd"].fillna(0).sum()
    rec_kwh = (df["Perda_Inic_kWh"].fillna(0) - df["Perda_Projetada_kWh"].fillna(0)).sum()
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(f"<div class='card-azul'><h2>{total}</h2><p>Trafos trabalhados</p></div>", unsafe_allow_html=True)
    c2.markdown(f"<div class='card-verde'><h2>{int(inc)} / {int(exc)}</h2><p>Incluidos / Excluidos</p></div>", unsafe_allow_html=True)
    c3.markdown(f"<div class='card-laranja'><h2>{rec_kwh:.0f} kWh</h2><p>Recuperacao estimada</p></div>", unsafe_allow_html=True)
    c4.markdown(f"<div class='card-vermelho'><h2>{int(df['Cod100_Qtd'].fillna(0).sum())} / {int(df['Cod200_Qtd'].fillna(0).sum())} / {int(df['Cod300_Qtd'].fillna(0).sum())}</h2><p>Notas 100 / 200 / 300</p></div>", unsafe_allow_html=True)
    st.write("Qtd por Eletricista")
    st.bar_chart(df.groupby("Eletricista").size())
    st.write("Notas por Codigo")
    st.bar_chart(pd.Series({"Cod 100": df["Cod100_Qtd"].fillna(0).sum(), "Cod 200": df["Cod200_Qtd"].fillna(0).sum(), "Cod 300": df["Cod300_Qtd"].fillna(0).sum()}))
    st.write("Evolucao - Perda Inicial vs Projetada vs Atual")
    evo = df[["Perda_Inicial_Pct", "Perda_Projetada_Pct", "Perda_Atual_Pct"]].fillna(0)
    st.line_chart(evo)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Trafos")
    st.download_button("Exportar Excel", buf.getvalue(), "trafos_export.xlsx")

elif menu == "Ranking do Mes":
    st.title("Ranking do Mes")
    if df.empty:
        st.warning("Sem dados")
        st.stop()
    df_r = df.copy()
    df_r["Data_Cadastro"] = pd.to_datetime(df_r["Data_Cadastro"], errors="coerce")
    df_r = df_r[df_r["Data_Cadastro"].dt.month == datetime.now().month]
    if df_r.empty:
        st.info("Nenhum trafo este mes, mostrando todos.")
        df_r = df.copy()
    df_r["Recuperacao"] = df_r["Perda_Inic_kWh"].fillna(0) - df_r["Perda_Projetada_kWh"].fillna(0)
    df_r["Recuperado_Faixa"] = ((df_r["Perda_Atual_Pct"].fillna(999) <= FAIXA_ADEQUADA) & (df_r["Perda_Inicial_Pct"].fillna(0) > FAIXA_ADEQUADA)).astype(int)
    g = df_r.groupby("Eletricista").agg(Trafos=("Codigo_Trafo", "count"), Recuperacao_kWh=("Recuperacao", "sum"), Trafos_Recuperados=("Recuperado_Faixa", "sum")).reset_index()
    st.subheader("Quem mais cadastrou trafos")
    st.dataframe(g.sort_values("Trafos", ascending=False), use_container_width=True)
    st.subheader("Quem mais trouxe recuperacao de energia (kWh)")
    st.dataframe(g.sort_values("Recuperacao_kWh", ascending=False), use_container_width=True)
    st.subheader(f"Quem mais recuperou trafos para faixa adequada - ate {FAIXA_ADEQUADA}%")
    st.dataframe(g.sort_values("Trafos_Recuperados", ascending=False), use_container_width=True)
    st.bar_chart(g.set_index("Eletricista")["Recuperacao_kWh"])

elif menu == "Painel Admin (so admin)":
    if role != "admin":
        st.error("Acesso negado. So administrativo.")
        st.stop()
    st.title("Painel Admin - Gerenciar Equipe")
    st.subheader("Usuarios cadastrados")
    dados_users = [{"Usuario": k, "Nome": v["nome"], "Senha": v["senha"], "Perfil": v["role"]} for k, v in USUARIOS.items()]
    st.dataframe(dados_users, use_container_width=True, hide_index=True)
    st.divider()
    st.subheader("Cadastrar novo eletricista / tecnico")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        novo_user = st.text_input("Usuario (login)")
    with c2:
        novo_nome = st.text_input("Nome que aparece")
    with c3:
        nova_senha = st.text_input("Senha", type="password")
    with c4:
        novo_role = st.selectbox("Perfil", ["eletricista", "tecnico", "admin"])
    if st.button("Salvar novo usuario"):
        if novo_user and novo_nome and nova_senha:
            if novo_user in USUARIOS:
                st.warning("Esse usuario ja existe")
            else:
                USUARIOS[novo_user] = {"senha": nova_senha, "role": novo_role, "nome": novo_nome}
                st.success(f"{novo_nome} cadastrado! Para ficar permanente, copia essa linha la pra cima no USUARIOS:")
                st.code(f'    "{novo_user}": {{"senha": "{nova_senha}", "role": "{novo_role}", "nome": "{novo_nome}"}},')
        else:
            st.error("Preenche usuario, nome e senha")
    st.divider()
    st.subheader("Base completa")
    st.dataframe(df, use_container_width=True)
    st.download_button("Baixar TUDO Excel", df.to_csv(index=False).encode("utf-8"), "base_completa.csv")