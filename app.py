import streamlit as st
from google import genai
from google.genai import types
import qrcode
from io import BytesIO
import time

st.set_page_config(page_title="EcoCidadania | Saberes e Vitrine Quilombola", page_icon="🌱", layout="wide")

st.title("🌱 EcoCidadania: Economia e Saberes Quilombolas")
st.caption("Dados públicos (OCMS/IBGE), inteligência artificial e vitrine digital para o desenvolvimento sustentável — Comunidade Quilombola Chácara do Buriti (Campo Grande - MS)")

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

# Puxa a chave automaticamente do cofre (Secrets)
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
        "🟢 Nível Verde (Público - Território, Censo & Cultura):",
        value="O projeto EcoCidadania: Economia e Saberes Quilombolas integra dados públicos (OCMS/IBGE), inteligência artificial e comunicação para fortalecer a Comunidade Quilombola Chácara do Buriti (zona rural de Campo Grande - MS, Cerrado). Segundo a Tabela 10090 do IBGE, o território possui 111 residentes rurais (57 homens e 54 mulheres; sendo 23 de 0-14 anos, 18 de 15-29 anos, 55 de 30-59 anos e 15 com 60 anos ou mais). A produção local é livre de venenos, baseada na agricultura familiar e no protagonismo das mulheres, como na Padaria Vó Arlinda, alinhada aos ODS 8, 10 e 12.",
        height=160
    )
    
    saber_amarelo = st.text_area(
        "🟡 Nível Amarelo (Restrito - Manejo & Planejamento):",
        value="Para controlar a mosca-branca e pulgões na couve e alface sem agrotóxico: usar calda de fumo com sabão de coco neutro ou extrato de folhas de nim pulverizado no final da tarde. O plantio de raízes (mandioca, batata-doce) deve respeitar a lua minguante. Estratégia: superar a ausência de divulgação em veículos locais com vitrines digitais e etiquetas QR Code.",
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
2. Se o usuário perguntar sobre manejo agrícola e o perfil atual for 'Público / Consumidor', informe educadamente que técnicas de cultivo são saberes restritos à comunidade.
3. Se a resposta não estiver no texto fornecido, diga: 'Ainda não temos esse saber registrado na base da Chácara do Buriti. Vamos conversar com os mais velhos ou com o Comitê Curador para registrar.' Nunca invente receitas, números ou técnicas.
4. Use linguagem acolhedora, clara e direta.

BASE DE CONHECIMENTO AUTORIZADA PARA ESTE PERFIL:
{base_autorizada}
"""

# Criação das Abas Principais
aba_vitrine_dados, aba_projeto, aba_assistente = st.tabs([
    "🏪 Vitrine Digital & Dados do Território",
    "📖 Conhecer o Projeto (EcoCidadania)", 
    "💬 Assistente da Roça e Cultura"
])

# --- ABA 1: VITRINE DIGITAL INTEGRADA AOS DADOS POPULACIONAIS ---
with aba_vitrine_dados:
    st.header("🏪 Vitrine Digital & Indicadores — Chácara do Buriti (MS)")
    st.markdown("Conheça a sociobiodiversidade, o perfil demográfico e os produtos sustentáveis da nossa comunidade quilombola.")

    # Bloco Superior: Dados Populacionais (Tabela 10090 - IBGE / OCMS)
    with st.container(border=True):
        st.subheader("📊 Retrato Demográfico do Território (IBGE - Tabela 10090 | OCMS)")
        c_m1, c_m2, c_m3, c_m4 = st.columns(4)
        c_m1.metric("População Residente (Rural)", "111 pessoas", "100% Território Quilombola")
        c_m2.metric("Homens / Mulheres", "57 H  |  54 M", "Protagonismo produtivo feminino")
        c_m3.metric("Força Produtiva (30–59 anos)", "55 residentes", "49,5% da população")
        c_m4.metric("Jovens (0–29) e Idosos (60+)", "41 jovens  |  15 idosos", "Guardiões dos saberes")

        with st.expander("🔍 Ver distribuição completa por faixa etária (Tabela 10090)"):
            f1, f2, f3, f4 = st.columns(4)
            f1.info("**0 a 14 anos:** 23 residentes (20,7%)")
            f2.info("**15 a 29 anos:** 18 residentes (16,2%)")
            f3.info("**30 a 59 anos:** 55 residentes (49,5%)")
            f4.info("**60 anos ou mais:** 15 residentes (13,5%)")

    st.divider()

    # Bloco Intermediário: Vitrine de Iniciativas Produtivas
    st.subheader("🥖🌿 Iniciativas Produtivas em Destaque")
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

    # Bloco Inferior: Gerador de Etiqueta QR Code com Dados Territoriais
    st.subheader("🏷️ Gerador de Etiqueta QR Code (Comunicação & Rastreabilidade)")
    st.caption("Gere uma etiqueta inteligente que conecta o produto ao perfil territorial e cultural da Chácara do Buriti.")
    
    col_in1, col_in2, col_in3 = st.columns(3)
    produto = col_in1.text_input("Produto para Etiqueta:", value="Pão Caseiro da Padaria Vó Arlinda")
    produtor = col_in2.text_input("Família / Grupo Produtor:", value="Associação das Mulheres - Chácara do Buriti")
    lote = col_in3.text_input("Ponto de Venda / Feira:", value="Feira Agroecológica - Campo Grande/MS")
    
    if st.button("Gerar Vitrine Mobile e Etiqueta QR Code", type="primary"):
        with st.spinner("Integrando dados territoriais e história do produto..."):
            prompt_mkt = f"""
            Com base nos dados do projeto EcoCidadania ({saber_verde}), crie uma descrição curta e impactante (máximo 5 linhas) para aparecer no celular de um consumidor que escaneou o QR Code do produto '{produto}', produzido por '{produtor}' ({lote}). 
            Inclua obrigatoriamente:
            - A origem na Comunidade Quilombola Chácara do Buriti (zona rural de Campo Grande/MS, onde vivem 111 residentes quilombolas);
            - A produção livre de agrotóxicos e o alinhamento com o consumo responsável (ODS 12).
            """
            try:
                texto_cliente, _ = consultar_ia_segura(client, [prompt_mkt], temp=0.4)
                
                qr = qrcode.QRCode(version=1, box_size=6, border=2)
                qr.add_data(f"ECOCIDADANIA - CHACARA DO BURITI (MS)\n111 Residentes Quilombolas | IBGE/OCMS\nProduto: {produto}\nProdutor: {produtor}\n\n{texto_cliente}")
                qr.make(fit=True)
                img_qr = qr.make_image(fill_color="black", back_color="white")
                
                buf = BytesIO()
                img_qr.save(buf, format="PNG")
                
                col_qr, col_preview = st.columns(2)
                with col_qr:
                    st.image(buf.getvalue(), caption="Etiqueta Pronta para Impressão")
                    st.download_button("Baixar Imagem do QR Code", data=buf.getvalue(), file_name="etiqueta_ecocidadania_buriti.png", mime="image/png")
                with col_preview:
                    st.markdown("### 📱 Visualização no Celular do Consumidor:")
                    st.success(f"**{produto}**\n\n📍 *Comunidade Quilombola Chácara do Buriti (111 residentes — Campo Grande/MS)*\n\n👩‍🌾 *{produtor} | {lote}*\n\n{texto_cliente}")
            except Exception as erro:
                st.error(f"⚠️ {erro}")

# --- ABA 2: CONHECER O PROJETO (ECOCIDADANIA) ---
with aba_projeto:
