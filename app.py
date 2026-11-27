import streamlit as st
from google import genai
from google.genai import types
import qrcode
from io import BytesIO
import time

st.set_page_config(page_title="EcoCidadania | Saberes Quilombolas", page_icon="🌱", layout="wide")

st.title("🌱 EcoCidadania: Economia e Saberes Quilombolas")
st.caption("Dados, inteligência artificial e comunicação para o desenvolvimento sustentável de comunidades tradicionais — Comunidade Quilombola Chácara do Buriti (Campo Grande - MS)")

# --- ABERTURA: APRESENTAÇÃO DO PROJETO E DADOS (IBGE, CENSO 2022 / OCMS) ---
with st.expander("📖 Conhecer o Projeto EcoCidadania e Dados do Território (IBGE, Censo 2022)", expanded=True):
    st.markdown("""
    **Objetivos do Projeto:** Organizar, valorizar e divulgar iniciativas econômicas de comunidades quilombolas integrando dados públicos (**Observatório da Cidadania de Mato Grosso do Sul - OCMS** e **IBGE**), inteligência artificial, gestão e comunicação. Alinhado aos **ODS 12** *(Consumo e Produção Responsáveis)*, **ODS 8** *(Trabalho Decente e Crescimento Econômico)* e **ODS 10** *(Redução das Desigualdades)*.
    """)
    
    st.markdown("**📊 População Residente em Territórios Quilombolas — Chácara do Buriti (IBGE, Censo 2022 — Tabela 10090):**")
    d1, d2, d3, d4, d5, d6, d7 = st.columns(7)
    d1.metric("Total (Rural)", "111")
    d2.metric("Mulheres", "54")
    d3.metric("Homens", "57")
    d4.metric("0 a 14 anos", "23")
    d5.metric("15 a 29 anos", "18")
    d6.metric("30 a 59 anos", "55")
    d7.metric("60 anos ou +", "15")

st.divider()

# Descobre automaticamente os modelos ativos na sua chave API para nunca dar erro 404
@st.cache_data(ttl=3600)
def obter_modelos_ativos(_client):
    ativos = []
    try:
        for m in _client.models.list():
            nome = m.name.replace("models/", "")
            acoes = getattr(m, "supported_actions", []) or getattr(m, "supported_generation_methods", []) or []
            if "gemini" in nome.lower() and ("generateContent" in acoes or not acoes):
                if "embedding" not in nome.lower() and "vision" not in nome.lower() and "image" not in nome.lower():
                    ativos.append(nome)
    except Exception:
        pass
    
    # Prioriza modelos Flash (mais rápidos e com maior limite gratuito)
    ativos.sort(key=lambda x: (0 if "flash" in x else 1, x))
    
    # Lista de segurança caso a listagem falhe
    padrao = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"]
    for p in padrao:
        if p not in ativos:
            ativos.append(p)
    return ativos

def consultar_ia_segura(client, conteudos, instrucao=None, temp=0.2):
    modelos = obter_modelos_ativos(client)
    ultimo_erro = ""
    for modelo in modelos:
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
            time.sleep(0.5)
            continue
    raise Exception(f"Não foi possível conectar aos modelos no momento. Tente novamente em alguns segundos. (Detalhe: {ultimo_erro})")

api_key = st.secrets.get("GEMINI_API_KEY", "")

with st.sidebar:
    st.header("🔐 Governança & Acesso")
    if not api_key:
        api_key = st.text_input("Cole sua Gemini API Key:", type="password")
    else:
        st.success("✅ Chave Conectada")
    
    perfil = st.radio(
        "Selecione o Perfil de Acesso:",
        ["Morador / Produtor (Nível Amarelo + Verde)", "Público / Consumidor (Apenas Nível Verde)"]
    )
    
    st.divider()
    st.subheader("📚 Base de Saberes (Simulação)")
    
    saber_verde = st.text_area(
        "🟢 Nível Verde (Público - História & Cultura):",
        value="A Comunidade Quilombola Chácara Buriti fica na zona rural de Campo Grande, MS, no bioma Cerrado. Segundo o IBGE, Censo 2022 (Tabela 10090), possui 111 residentes rurais (54 mulheres e 57 homens; sendo 23 de 0 a 14 anos, 18 de 15 a 29 anos, 55 de 30 a 59 anos e 15 com 60 anos ou mais). Nossa produção é livre de venenos, baseada na agricultura familiar e na força das mulheres. A Padaria Vó Arlinda resgata receitas tradicionais de pães, bolos de mandioca e quitandas feitas com ingredientes da própria terra.",
        height=140
    )
    
    saber_amarelo = st.text_area(
        "🟡 Nível Amarelo (Restrito - Manejo & Roça):",
        value="Para controlar a mosca-branca e pulgões na couve e alface sem agrotóxico: usar calda de fumo com sabão de coco neutro ou extrato de folhas de nim pulverizado no final da tarde. O plantio de raízes (mandioca, batata-doce) deve respeitar a lua minguante para dar mais força na terra e evitar pragas.",
        height=130
    )

if not api_key:
    st.warning("👈 Insira sua chave da Gemini API na barra lateral para iniciar o teste.")
    st.stop()

client = genai.Client(api_key=api_key.strip())

if "Morador" in perfil:
    base_autorizada = f"[DADOS PÚBLICOS - NÍVEL VERDE]:\n{saber_verde}\n\n[DADOS COMUNITÁRIOS - NÍVEL AMARELO]:\n{saber_amarelo}"
else:
    base_autorizada = f"[DADOS PÚBLICOS - NÍVEL VERDE]:\n{saber_verde}"

instrucao_sistema = f"""
Você é o assistente técnico e cultural da Comunidade Quilombola Chácara Buriti (MS).
REGRAS ESTRITAS:
1. Responda EXCLUSIVAMENTE com base nas informações fornecidas abaixo.
2. Se o usuário perguntar sobre manejo agrícola e o perfil atual for 'Público / Consumidor', informe educadamente que técnicas de cultivo são saberes restritos à comunidade.
3. Se a resposta não estiver no texto fornecido, diga: 'Ainda não temos esse saber registrado na base da Chácara Buriti. Vamos conversar com os mais velhos ou com o Comitê Curador para registrar.' Nunca invente receitas ou técnicas.
4. Use linguagem acolhedora, clara e direta.

BASE DE CONHECIMENTO AUTORIZADA PARA ESTE PERFIL:
{base_autorizada}
"""

aba1, aba2 = st.tabs(["💬 Assistente da Roça e Cultura", "🏷️ Gerador de Etiqueta & QR Code"])

with aba1:
    st.subheader("Tire dúvidas sobre manejo, receitas ou história do território")
    
    col1, col2 = st.columns(2)
    with col1:
        pergunta_texto = st.text_input("Digite sua pergunta (ex: Como combater mosca-branca na couve?):")
    with col2:
        audio_gravado = st.audio_input("Ou grave uma pergunta por voz:")

    if st.button("Consultar Saberes", type="primary"):
        conteudos = []
        if audio_gravado is not None:
            bytes_audio = audio_gravado.read()
            conteudos.append(types.Part.from_bytes(data=bytes_audio, mime_type="audio/wav"))
            conteudos.append("Ouça a pergunta do morador/visitante neste áudio e responda seguindo as regras do sistema.")
        elif pergunta_texto:
            conteudos.append(pergunta_texto)
        else:
            st.warning("⚠️ Digite uma pergunta ou grave um áudio antes de clicar no botão.")
            st.stop()

        with st.spinner("Consultando a base da Chácara Buriti..."):
            try:
                texto_resposta, modelo_usado = consultar_ia_segura(client, conteudos, instrucao_sistema, temp=0.2)
                st.success(f"Resposta do Sistema (via {modelo_usado}):")
                st.write(texto_resposta)
            except Exception as erro:
                st.error(f"⚠️ {erro}")

with aba2:
    st.subheader("Rastreabilidade e História para Produtos nas Feiras")
    
    c1, c2, c3 = st.columns(3)
    produto = c1.text_input("Nome do Produto:", value="Pão Caseiro da Padaria Vó Arlinda")
    produtor = c2.text_input("Família / Produtor(a):", value="Associação das Mulheres - Chácara Buriti")
    lote = c3.text_input("Data da Colheita / Produção:", value="Hoje - Feira Agroecológica CG")
    
    if st.button("Gerar História e Etiqueta QR Code"):
        with st.spinner("Criando texto de valorização cultural..."):
            prompt_mkt = f"""
            Com base na história pública da Chácara Buriti ({saber_verde}), escreva um texto curto e emocionante (máximo 4 linhas) para ser exibido no celular de um cliente que escaneou o QR Code do produto '{produto}', feito por '{produtor}' ({lote}). Destaque a produção sem veneno no Cerrado e o fortalecimento quilombola.
            """
            try:
                texto_cliente, _ = consultar_ia_segura(client, [prompt_mkt], temp=0.4)
                
                qr = qrcode.QRCode(version=1, box_size=6, border=2)
                qr.add_data(f"CHACARA BURITI (MS)\nProduto: {produto}\nProdutor: {produtor}\n\n{texto_cliente}")
                qr.make(fit=True)
                img_qr = qr.make_image(fill_color="black", back_color="white")
                
                buf = BytesIO()
                img_qr.save(buf, format="PNG")
                
                col_qr, col_preview = st.columns(2)
                with col_qr:
                    st.image(buf.getvalue(), caption="Etiqueta para Embalagem")
                    st.download_button("Baixar QR Code", data=buf.getvalue(), file_name="etiqueta_buriti.png", mime="image/png")
                with col_preview:
                    st.markdown("### 📱 O que cliente vê ao apontar a câmera:")
                    st.info(f"**{produto}**\n\n*{produtor} — {lote}*\n\n{texto_cliente}")
            except Exception as erro:
                st.error(f"⚠️ {erro}")
