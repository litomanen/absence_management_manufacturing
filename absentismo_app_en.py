import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import base64

def carregar_imagem_base64(caminho_imagem):
    with open(caminho_imagem, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode()
    return f"data:image/png;base64,{encoded}"

# 1. Configuração da Página
st.set_page_config(
    page_title="Industrial Workforce Absenteeism Analytics",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. CSS Avançado para Design Executivo e Moderno
st.markdown("""
    <style>
        /* Fundo geral da aplicação */
        .main {
            background-color: #f4f6f9;
        }
        
        /* Barra Lateral (Sidebar) */
        [data-testid="stSidebar"] {
            background-color: #1e293b;
            color: #ffffff;
        }
        [data-testid="stSidebar"] label {
            color: #e2e8f0 !important;
            font-weight: 500;
        }
        
        /* Cabeçalho / Banner do Projeto */
        .executive-header {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            padding: 24px 30px;
            border-radius: 12px;
            color: white;
            margin-bottom: 25px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        }
        .executive-header h1 {
            color: #ffffff !important;
            font-size: 1.8rem !important;
            margin-bottom: 8px;
        }
        .executive-header p {
            color: #94a3b8;
            font-size: 0.95rem;
            margin: 0;
        }

        /* Cartões de Métricas (KPIs) */
        div.stMetric {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            padding: 18px 22px;
            border-radius: 10px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            border: 1px solid #334155;
            transition: all 0.3s ease;
        }
        div.stMetric label {
            color: #94a3b8 !important;
            font-weight: 500;
        }
        div.stMetric [data-testid="stMetricValue"] {
            color: #ffffff !important;
            font-weight: 700;
        }
D
        /* FORÇAR O CARTÃO ESCURO NOS CONTENTORES COM BORDA */
        [data-testid="stVerticalBlock"] [data-testid="stContainer"] {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%) !important;
            border-radius: 12px !important;
            border: 1px solid #334155 !important;
            padding: 15px !important;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15) !important;
        }

        /* Garantir que os títulos dentro dos cartões escuros ficam brancos */
        [data-testid="stContainer"] h3 {
            color: #ffffff !important;
            font-family: 'Inter', sans-serif;
            font-weight: 600;
            font-size: 1.15rem !important;
            margin-bottom: 10px;
        }
    </style>
""", unsafe_allow_html=True)

# 3. Cabeçalho Executivo Visual no Topo da Página
# Supondo que guardaste a imagem da fábrica como 'logo_fabrica.png' na pasta do projeto
img_base64 = carregar_imagem_base64("fabrica_logo.png")

st.markdown(f"""
    <div class="executive-header" style="display: flex; align-items: center; gap: 18px;">
        <img src="{img_base64}" style="width: 60px; height: 60px;">
        <div>
            <h1 style="margin: 0; font-size: 1.6rem; color: #ffffff; line-height: 1.2;">Direct Labor Absenteeism Analytics</h1>
            <p style="margin: 6px 0 0 0; color: #94a3b8; font-size: 0.9rem;"><b>Project Overview:</b> Advanced workforce analytics focused on direct labor (MOD), time deviation monitoring, and Pareto-based analysis to identify key absenteeism drivers and support resource optimization in industrial operations.</p>
        </div>
    </div>
""", unsafe_allow_html=True)

@st.cache_data
def carregar_dados():
    ficheiro_excel = "base de dados/absentismo_tratado_para_powerbi1.xlsx"
    df = pd.read_excel(ficheiro_excel)
    
    return df

df = carregar_dados()

# --- TRATAMENTO PREPARATÓRIO DA COLUNA DATA ---
# Garante que a coluna de data é do tipo datetime
if 'Data' in df.columns:
    df['Data'] = pd.to_datetime(df['Data'])
    df['Ano'] = df['Data'].dt.year
    df['Mes_Num'] = df['Data'].dt.month
    
    # Mapeamento para nomes de meses em português
    meses_pt = {
            1: 'January', 2: 'February', 3: 'March', 4: 'April',
            5: 'May', 6: 'June', 7: 'July', 8: 'August',
            9: 'September', 10: 'October', 11: 'November', 12: 'December'
    }
    df['Mes_Nome'] = df['Mes_Num'].map(meses_pt)

# --- FILTROS LATERAIS (Barra Lateral) ---
st.sidebar.header("Dashboard Filters")

# 1. Filtro de Ano
anos_disponiveis = sorted(df['Ano'].dropna().unique().astype(int))
ano_selecionado = st.sidebar.selectbox("Select Year:", options=["All"] + list(anos_disponiveis))

# Filtrar o DataFrame por Ano
df_filtrado = df.copy()
if ano_selecionado != "All":
    df_filtrado = df_filtrado[df_filtrado['Ano'] == int(ano_selecionado)]

# 2. Filtro de Mês
meses_no_df = df_filtrado[['Mes_Num', 'Mes_Nome']].drop_duplicates().sort_values('Mes_Num')
lista_meses = meses_no_df['Mes_Nome'].tolist()

mes_selecionado = st.sidebar.selectbox("Select Month:", options=["All"] + lista_meses)

# Filtrar o DataFrame por Mês
if mes_selecionado != "All":
    df_filtrado = df_filtrado[df_filtrado['Mes_Nome'] == mes_selecionado]


# --- CÁLCULO DINÂMICO DE KPIS E DELTA ---

# 1. Métricas do período atual (filtrado)
total_obj = df_filtrado['Horas_Objectivo'].sum() if 'Horas_Objectivo' in df_filtrado.columns else 0
total_aus = df_filtrado['Horas_Ausencia'].sum() if 'Horas_Ausencia' in df_filtrado.columns else 0
taxa_global = (total_aus / total_obj * 100) if total_obj > 0 else 0

# 2. Cálculo do Delta (Comparação com Ano Anterior)
delta_str = None

if ano_selecionado != "All":
    ano_atual = int(ano_selecionado)
    ano_anterior = ano_atual - 1
    
    # Filtrar dados do ano anterior (aplicando o mesmo filtro de mês se selecionado)
    df_ano_ant = df[df['Ano'] == ano_anterior]
    if mes_selecionado != "Todos":
        df_ano_ant = df_ano_ant[df_ano_ant['Mes_Nome'] == mes_selecionado]
        
    obj_ant = df_ano_ant['Horas_Objectivo'].sum() if 'Horas_Objectivo' in df_ano_ant.columns else 0
    aus_ant = df_ano_ant['Horas_Ausencia'].sum() if 'Horas_Ausencia' in df_ano_ant.columns else 0
    
    if obj_ant > 0:
        taxa_anterior = (aus_ant / obj_ant * 100)
        diferenca_pp = taxa_global - taxa_anterior
        delta_str = f"{diferenca_pp:+.2f}% vs {ano_anterior}".replace(".", ",")

# --- EXIBIÇÃO DOS KPIS ---
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="📅 Total Planned Hours", 
        value=f"{total_obj:,.1f} h".replace(",", "X").replace(".", ",").replace("X", ".")
    )
with col2:
    st.metric(
        label="⏱️ Total Absence Hours", 
        value=f"{total_aus:,.1f} h".replace(",", "X").replace(".", ",").replace("X", ".")
    )
with col3:
    st.metric(
        label="📉 Overall Absenteeism Rate", 
        value=f"{taxa_global:.2f}%".replace(".", ","),
        delta=delta_str,
        delta_color="inverse"  # No absentismo, se a taxa desce (negativo) é VERDE, se sobe é VERMELHO
    )

st.markdown("---")

# --- GRÁFICOS INTERATIVOS COM PLOTLY ---
col_graf1, col_graf2 = st.columns(2)

# --- GRÁFICOS INTERATIVOS COM PLOTLY ---
col_graf1, col_graf2 = st.columns(2)

with col_graf1:
        st.subheader("Workforce Absences by Type")

        # 1. Filtrar apenas registos onde houve efetivamente ausência (> 0 horas)
        df_ausencias = df_filtrado[df_filtrado['Horas_Ausencia'] > 0].copy()

        # 2. Tratar nulos ou categorias não classificadas se existirem
        if 'Categoria_Ausencia' in df_ausencias.columns:
            df_ausencias['Categoria_Ausencia'] = df_ausencias['Categoria_Ausencia'].fillna('Other / Unspecified')
            
            # --- TRADUÇÃO DAS CATEGORIAS PARA INGLÊS ---
            traducao_categorias = {
                "Baixa Médica": "Medical Leave",
                "Falta Justificada (Outras)": "Justified Absence (Other)",
                "Licença / Amamentação": "Leave / Nursing",
                "Falta Justificada (Família)": "Family Justified Absence",
                "Falta Injustificada": "Unjustified Absence",
                "Outras / Não Esp.": "Other / Unspecified"
            }
            df_ausencias['Categoria_Ausencia'] = df_ausencias['Categoria_Ausencia'].replace(traducao_categorias)
            # -------------------------------------------
            
            # 4. Agrupar e ordenar
            df_cat = df_ausencias.groupby('Categoria_Ausencia')['Horas_Ausencia'].sum().reset_index()
            df_cat = df_cat.sort_values(by='Horas_Ausencia', ascending=False)

            # 5. Gerar o gráfico limpo com Plotly (labels traduzidos)
            fig_cat = px.bar(
                df_cat, 
                x='Categoria_Ausencia', 
                y='Horas_Ausencia',
                text_auto='.1f',
                color='Categoria_Ausencia',
                labels={'Categoria_Ausencia': 'Category', 'Horas_Ausencia': 'Total Hours'}
            )

            # Configurar o gráfico com o interior limpo (branco) e fundo exterior transparente
            fig_cat.update_layout(
                paper_bgcolor='#1e293b',        # Cor escura executiva para a moldura exterior
                plot_bgcolor='white',           # Interior do gráfico branco para leitura perfeita
                showlegend=False, 
                xaxis_title="",
                margin=dict(t=60, b=40, l=40, r=40),  # Margens geram o efeito de "moldura"
                font=dict(color="#1e293b", size=12),
                xaxis=dict(showgrid=False, 
                           tickfont=dict(color="#ffffff"), 
                           tickangle=-45),
                yaxis=dict(title=dict(text="Total Hours", # Traduzido para inglês
                                     font=dict(color="white")), 
                           showgrid=True, 
                           gridcolor='rgba(0,0,0,0.15)',     # Linhas da grelha mais visíveis
                           gridwidth=1,                      # Espessura da linha da grelha
                           range=[0, 15000],                 # Define o teto máximo da escala
                           dtick=2500,                       # Cria passos de 2.5k em 2.5k
                           tickfont=dict(color="#ffffff"))
            )
            st.plotly_chart(fig_cat, use_container_width=True)
        else:
            st.warning("The 'Categoria_Ausencia' column was not found in the file.")

with col_graf2:
    st.subheader("Employee Absenteeism Ranking")
    # Agrupar por colaborador
    df_colab = df_filtrado.groupby('Nome')['Horas_Ausencia'].sum().reset_index()
    df_colab = df_colab.sort_values(by='Horas_Ausencia', ascending=False).head(10)
    
    fig_colab = px.bar(
        df_colab, 
        x='Horas_Ausencia', 
        y='Nome',
        orientation='h',
        text_auto='.1f',
        labels={'Horas_Ausencia': 'Total Hours', 'Nome': 'Employee'}
    )
    fig_colab.update_layout(
        paper_bgcolor='#1e293b',        # Moldura escura exterior
        plot_bgcolor='white',           # Interior branco limpo
        showlegend=False,
        margin=dict(t=60, b=40, l=40, r=40),
        font=dict(color="#1e293b"),
        yaxis=dict(title=dict(text="Employee", font=dict(color="white")), # Traduzido para inglês
            categoryorder='total ascending', 
            showgrid=False, 
            tickfont=dict(color="#ffffff")
        ),
        xaxis=dict(
            title=dict(text="Total Hours", font=dict(color="white")), # Traduzido para inglês
            showgrid=True, 
            gridcolor='rgba(0,0,0,0.15)', 
            gridwidth=1,
            tickfont=dict(color="#ffffff")
        )
    )
    
    st.plotly_chart(fig_colab, use_container_width=True)

with st.container():
    st.subheader("📊 Identification of Major Absenteeism Contributors")

    # 1. Agrupar dados por colaborador e somar as horas de ausência
    df_pareto = df_filtrado[df_filtrado['Horas_Ausencia'] > 0].groupby('Nome')['Horas_Ausencia'].sum().reset_index()
    
    # 2. Ordenar do maior para o menor e calcular acumulados
    df_pareto = df_pareto.sort_values(by='Horas_Ausencia', ascending=False).reset_index(drop=True)
    df_pareto['Porcentagem_Individual'] = (df_pareto['Horas_Ausencia'] / df_pareto['Horas_Ausencia'].sum()) * 100
    df_pareto['Porcentagem_Acumulada'] = df_pareto['Porcentagem_Individual'].cumsum()

    # 3. Limitar opcionalmente ao Top 15 ou mostrar todos (o Pareto foca-se habitualmente nos principais)
    df_pareto_top = df_pareto.head(15)

    # 4. Criar figura combinada (Barras + Linha de Pareto)
    fig_pareto = go.Figure()

    # Adicionar as Barras (Horas de Ausência por Colaborador)
    fig_pareto.add_trace(
        go.Bar(
            x=df_pareto_top['Nome'],
            y=df_pareto_top['Horas_Ausencia'],
            name='Absence Hours',  # Traduzido
            marker_color='rgb(31, 119, 180)',
            yaxis='y'
        )
    )

    # Adicionar a Linha Acumulada (Curva de Pareto %)
    fig_pareto.add_trace(
        go.Scatter(
            x=df_pareto_top['Nome'],
            y=df_pareto_top['Porcentagem_Acumulada'],
            name='Cumulative (%)',  # Traduzido
            mode='lines+markers',
            marker_color='rgb(255, 127, 14)',
            yaxis='y2'
        )
    )

    # Configurar o layout duplo eixo (Eixo Y esquerdo para horas, direito para %)
    fig_pareto.update_layout(
        paper_bgcolor='#1e293b',        # Moldura escura exterior
        plot_bgcolor='white',           # Interior branco limpo
        xaxis=dict(
            title=dict(text="Employee", font=dict(color="white")),  # Traduzido
            tickangle=-45,                # Ângulo positivo (esquerda para direita)
            showgrid=False,
            tickfont=dict(color="#ffffff")
        ),
        yaxis=dict(
            title=dict(text="Total Absence Hours", font=dict(color="white")),  # Traduzido
            side='left',
            showgrid=True,
            gridcolor='rgba(0,0,0,0.15)',
            tickfont=dict(color="#1e293b")
        ),
        yaxis2=dict(
            title=dict(text="Cumulative Percentage (%)", font=dict(color="white")),  # Traduzido
            side='right',
            overlaying='y',
            range=[0, 105],
            showgrid=False,
            tickfont=dict(color="#1e293b")
        ),
        legend=dict(
            x=0.65, y=1.20, 
            orientation='h', 
            font=dict(color="white"),
            bgcolor='rgba(0,0,0,0)'
        ),
        margin=dict(t=80, b=80, l=60, r=60)
    )

    st.plotly_chart(fig_pareto, use_container_width=True)

# --- SECÇÃO TÉCNICA (Transparência de Engenharia de Dados) ---
with st.expander("🔍 Data Engineering & ETL Technical Details"):
    st.markdown("""
    * **Date Transformation:** Engineered a robust process to convert malformed datetime values (e.g., 1900-01-01 08:00 anomalies) into decimal-hour numerical format (float64)
    * **Data Quality & Standardization:** Applied string normalization, accent removal, and filtered out Production Back Office records to ensure a consistent analysis focused exclusively on Direct Labor.
    * **Tech Stack:** `Python`, `Pandas`, `Streamlit`, `Plotly`.
    """)
