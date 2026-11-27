import streamlit as st
from google import genai
from google.genai import types
import qrcode
from io import BytesIO
import time

st.set_page_config(page_title="EcoCidadania | Saberes e Vitrine Quilombola", page_icon="🌱", layout="wide")

st.title("🌱 EcoCidadania: Economia e Saberes Quilombolas")
st.caption("Dados públicos (OCMS / IBGE, Censo 2022), inteligência artificial e comunicação para o desenvolvimento sustentável — Comunidade Quilombola Chácara do Buriti (Campo Grande - MS)")

MODELOS_RESERVA = ["gemini-3.8-flash", "gemini-3.8-flash-lite", "gemini-2.5-flash-lite", "gemini-3.8-pro"]

def consultar_ia_segura(client, conteudos, instrucao=None, temp=0.2):
    ultimo_erro = ""
    for modelo in MODELOS_RESERVA:
        try:
            config = types.GenerateContentConfig(temperature=temp)
            if instrucao:
                config.system_instruction = instrucao
                
            resposta = client.models.generate_content(
                model=modelo,
                contents=conteudos,
                config=config
            )
            return resposta.text, modelo
        except Exception as e:
            ultimo_erro = str(e)
            time.sleep(1)
            continue
    raise Exception(f"Servidores gratuitos ocupados no momento. Tente novamente em alguns segundos. ({ultimo_erro})")

api_key = st.secrets.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.header("🔐 Governança & Acesso")
    if not api_key:
        api_key = st.text_input("Cole sua Gemini API Key:", type="password")
    else:
        st.success("✅ Sistema Conectado (Chave Segura)")
    
    perfil = st.radio(
        "Selecione o Perfil de Acesso:",
        ["Morador / Produtor (Nível Amarelo + Verde)", "Público / Consumidor (Apenas Nível Verde)"]
    )
    
    st.divider()
    st.subheader("📚 Base de Saberes & Dados")
    
    saber_verde = st.text_area(
        "🟢 Nível Verde (Público - Território, Censo 2022 & Cultura):",
        value="O projeto EcoCidadania: Economia e Saberes Quilombolas integra dados públicos (OCMS e IBGE, Censo 2022 - Tabela 10090), inteligência artificial e comunicação para fortalecer a Comunidade Quilombola Chácara do Buriti (zona rural de Campo Grande - MS, Cerrado). Segundo o IBGE, Censo 2022, o território possui 111 residentes em área rural (57 homens e 54 mulheres; sendo 23 de 0 a 14 anos, 18 de 15 a 29 anos, 55 de 30 a 59 anos e 15 com 60 anos ou mais). A produção local é livre de venenos, baseada na agricultura familiar e no protagonismo das mulheres, como na Padaria Vó Arlinda, alinhada aos ODS 8, 10 e 12.",
        height=160
    )
    
    saber_amarelo = st.text_area(
        "🟡 Nível Amarelo (Restrito - Manejo & Controle de Pragas):",
        value="Para controlar a mosca-branca e pulgões na couve e alface sem agrotóxico: usar calda de fumo com sabão de coco neutro ou extrato de folhas de nim pulverizado no final da tarde. O plantio de raízes (mandioca, batata-doce) deve respeitar a lua minguante. Estratégia: fortalecer a divulgação comunitária com vitrines digitais e etiquetas QR Code.",
        height=130
    )

if not api_key:
    st.warning("👈 Insira sua chave da Gemini API na barra lateral para iniciar.")
    st.stop()

client = genai.Client(api_key=api_key.strip())

if "Morador" in perfil:
    base_autorizada = f"[DADOS PÚBLICOS - NÍVEL VERDE]:\n{saber_verde}\n\n[DADOS COMUNITÁRIOS - NÍVEL AMARELO]:\n{saber_amarelo}"
else:
    base_autorizada = f"[DADOS PÚBLICOS - NÍVEL VERDE]:\n{saber_verde}"

instrucao_sistema = f"""
Você é o assistente técnico e cultural do projeto EcoCidadania na Comunidade Quilombola Chácara do Buriti (Campo Grande - MS).
REGRAS ESTRITAS:
1. Responda EXCLUSIVAMENTE com base nas informações fornecidas abaixo.
2. Se o usuário perguntar sobre manejo agrícola ou controle de pragas e o perfil atual for 'Público / Consumidor', informe educadamente que técnicas de cultivo são saberes restritos à comunidade.
3. Se a resposta não estiver no texto fornecido, diga: 'Ainda não temos esse saber registrado na base da Chácara do Buriti. Vamos conversar com os mais velhos ou com o Comitê Curador para registrar.' Nunca invente receitas, números ou técnicas.
4. Use linguagem acolhedora, clara e direta.

BASE DE CONHECIMENTO AUTORIZADA PARA ESTE PERFIL:
{base_autorizada}
"""

aba_projeto, aba_vitrine, aba_assistente = st.tabs([
    "📖 1. Conhecer o Projeto & Dados", 
    "🏪 2. Vitrine Digital & QR Code",
    "💬 3. Saberes da Roça & Controle de Pragas"
])

# --- ABA 1: APRESENTAÇÃO DO PROJETO (OBJETIVOS) E DADOS POPULACIONAIS ---
with aba_projeto:
    st.header("EcoCidadania: Economia e Saberes Quilombolas")
    st.markdown("*Dados, inteligência artificial e comunicação para o desenvolvimento sustentável de comunidades tradicionais.*")
    
    st.divider()

    # Dados Populacionais (IBGE, Censo 2022 - Tabela 10090)
    with st.container(border=True):
        st.subheader("📊 Retrato Demográfico do Território")
        st.caption("Fonte: IBGE, Censo 2022 (Tabela 10090) | Contextualização: Observatório da Cidadania de Mato Grosso do Sul (OCMS)")
        
        c_m1, c_m2, c_m3, c_m4 = st.columns(4)
        c_m1.metric("População Residente", "111 residentes", "Situação: RURAL")
        c_m2.metric("Distribuição por Sexo", "57 Homens | 54 Mulheres", "Equilíbrio demográfico")
        c_m3.metric("Faixa Adulta (30 a 59 anos)", "55 residentes", "49,5% da comunidade")
        c_m4.metric("Jovens e Idosos", "41 jovens (0–29) | 15 idosos (60+)", "Transmissão intergeracional")

        with st.expander("🔍 Ver detalhamento por faixa etária (IBGE, Censo 2022)"):
            f1, f2, f3, f4 = st.columns(4)
            f1.info("**0 a 14 anos:** 23 residentes")
            f2.info("**15 a 29 anos:** 18 residentes")
            f3.info("**30 a 59 anos:** 55 residentes")
            f4.info("**60 anos ou mais:** 15 residentes")

    st.divider()

    # Objetivos e Estrutura do Projeto
    col_esq, col_dir = st.columns(2)
    with col_esq:
        st.subheader("🎯 Objetivos do Projeto")
        st.write("""
        * **Organizar, valorizar e divulgar** iniciativas econômicas de comunidades quilombolas por meio da integração entre dados públicos, inteligência artificial, gestão e comunicação;
        * **Integrar indicadores territoriais** organizados pelo Observatório da Cidadania de Mato Grosso do Sul (OCMS) e pelo IBGE (Censo 2022) para apoiar o planejamento de ações de desenvolvimento sustentável;
        * **Ampliar a visibilidade da produção local** e dos saberes tradicionais, fortalecendo a economia comunitária e incentivando o consumo responsável;
        * **Estruturar soluções replicáveis** a partir da Comunidade Quilombola Chácara do Buriti (Campo Grande - MS) para outros territórios quilombolas de Mato Grosso do Sul.
        """)
        
        st.subheader("👥 Público Beneficiado")
        st.write("Moradores e produtores da **Comunidade Quilombola Chácara do Buriti**, em Campo Grande (MS), com potencial de aplicação em outras comunidades quilombolas de Mato Grosso do Sul.")

    with col_dir:
        st.subheader("💡 Eixos de Atuação (Solução Proposta)")
        st.write("""
        O protótipo estrutura-se em três funcionalidades principais:
        1. **Mapeamento** de iniciativas produtivas locais;
        2. **Planejamento** de estratégias de valorização e sustentabilidade;
        3. **Vitrine digital** para divulgação de produtos, atividades econômicas e práticas sustentáveis.
        """)
        
        st.subheader("🤖 Papel da Inteligência Artificial")
        st.write("Auxiliar na organização e classificação das informações, elaboração de descrições de produtos, estratégias de divulgação e apoio ao planejamento de ações sustentáveis — com validação comunitária, respeito à identidade cultural e privacidade.")
        
        st.subheader("🌍 Alinhamento aos Objetivos de Desenvolvimento Sustentável (ODS)")
        st.markdown("""
        * **ODS 12:** Consumo e Produção Responsáveis *(Foco principal)*
        * **ODS 8:** Trabalho Decente e Crescimento Econômico
        * **ODS 10:** Redução das Desigualdades
        """)

# --- ABA 2: VITRINE DIGITAL & QR CODE ---
with aba_vitrine:
    st.header("🏪 Vitrine Digital — Iniciativas Produtivas da Chácara do Buriti")
    st.markdown("Divulgação das atividades econômicas locais, práticas sustentáveis e rastreabilidade para fortalecimento comunitário.")

    v1, v2, v3 = st.columns(3)
    
    with v1:
        with st.container(border=True):
            st.markdown("### 🍞 Padaria Vó Arlinda")
            st.caption("Panificação Artesanal & Resgate Cultural")
            st.write("Pães caseiros, bolos de mandioca e quitandas produzidas pelas mulheres da comunidade com receitas tradicionais e ingredientes locais.")
            st.markdown("**Selo:** *Produção Quilombola • ODS 8 e 12*")

    with v2:
        with st.container(border=True):
            st.markdown("### 🥬 Hortaliças Agroecológicas")
            st.caption("Agricultura Familiar Livre de Agrotóxicos")
            st.write("Couve, alface, cheiro-verde e legumes cultivados no Cerrado com manejo biológico e controle natural de pragas.")
            st.markdown("**Selo:** *100% Sem Veneno • Cerrado Vivo*")

    with v3:
        with st.container(border=True):
            st.markdown("### 🍠 Raízes e Saberes da Terra")
            st.caption("Cultivo Tradicional & Calendário Lunar")
            st.write("Mandioca, batata-doce e frutos do Cerrado cultivados respeitando os ciclos naturais e o conhecimento transmitido pelos 15 anciãos do território.")
            st.markdown("**Selo:** *Saberes Ancestrais • ODS 12*")

    st.divider()

    st.subheader("🏷️ Gerador de Etiqueta QR Code (Comunicação & Rastreabilidade)")
    st.caption("Gere uma etiqueta inteligente que conecta o produto ao perfil territorial (111 residentes — IBGE, Censo 2022) e cultural da Chácara do Buriti.")
    
    col_in1, col_in2, col_in3 = st.columns(3)
