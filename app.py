import streamlit as st
from google import genai
from google.genai import types
import qrcode
from io import BytesIO
import time

st.set_page_config(page_title="EcoCidadania | Saberes Quilombolas - Chácara do Buriti", page_icon="🌱", layout="wide")

st.title("🌱 EcoCidadania: Economia e Saberes Quilombolas")
st.caption("Dados, inteligência artificial e comunicação para o desenvolvimento sustentável da Comunidade Quilombola Chácara do Buriti (Campo Grande - MS)")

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

# Puxa a chave automaticamente do cofre (Secrets) se estiver na nuvem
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
        "🟢 Nível Verde (Público - História, Projeto & Censo):",
        value="O projeto EcoCidadania: Economia e Saberes Quilombolas integra dados públicos (OCMS/IBGE), inteligência artificial e comunicação para fortalecer a Comunidade Quilombola Chácara do Buriti (zona rural de Campo Grande - MS, Cerrado). Segundo a Tabela 10090 do IBGE, o território possui 111 residentes rurais (57 homens e 54 mulheres; sendo 23 de 0-14 anos, 18 de 15-29 anos, 55 de 30-59 anos e 15 com 60 anos ou mais). A produção local é livre de venenos, baseada na agricultura familiar e na força das mulheres, como na Padaria Vó Arlinda, alinhada aos ODS 8, 10 e 12.",
        height=150
    )
    
    saber_amarelo = st.text_area(
        "🟡 Nível Amarelo (Restrito - Manejo & Planejamento):",
        value="Para controlar a mosca-branca e pulgões na couve e alface sem agrotóxico: usar calda de fumo com sabão de coco neutro ou extrato de folhas de nim pulverizado no final da tarde. O plantio de raízes (mandioca, batata-doce) deve respeitar a lua minguante. Estratégia de comunicação: superar a ausência de divulgação em veículos locais criando vitrines digitais e etiquetas QR Code.",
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

# Criação das 3 Abas Principais
aba_projeto, aba1, aba2 = st.tabs([
    "📖 Conhecer o Projeto", 
    "💬 Assistente da Roça e Cultura", 
    "🏷️ Vitrine Digital & QR Code"
])

# --- ABA 0: CONHECER O PROJETO (ECOCIDADANIA) ---
with aba_projeto:
    st.header("EcoCidadania: Economia e Saberes Quilombolas")
    st.markdown("*Dados, inteligência artificial e comunicação para o desenvolvimento sustentável de comunidades tradicionais.*")
    
    st.divider()
    
    # Indicadores Demográficos (Tabela 10090)
    st.subheader("📊 Perfil Territorial — Chácara do Buriti (Zona Rural)")
    st.caption("Fonte: IBGE (Tabela 10090 - População residente em Territórios Quilombolas) | Contextualização: Observatório da Cidadania de MS (OCMS)")
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("População Total (Rural)", "111 residentes", "100% Território Quilombola")
    m2.metric("Distribuição por Sexo", "57 Homens | 54 Mulheres", "Equilíbrio demográfico")
    m3.metric("População Ativa (30 a 59 anos)", "55 pessoas", "49,5% da comunidade")
    m4.metric("Jovens e Anciãos", "41 jovens (0-29) | 15 idosos (60+)", "Transmissão intergeracional")
    
    with st.expander("Ver detalhamento por faixa etária (Tabela 10090)"):
        c_et1, c_et2, c_et3, c_et4 = st.columns(4)
        c_et1.info("**0 a 14 anos:** 23 residentes")
        c_et2.info("**15 a 29 anos:** 18 residentes")
        c_et3.info("**30 a 59 anos:** 55 residentes")
        c_et4.info("**60 anos ou mais:** 15 residentes")

    st.divider()

    # Estrutura do Projeto em 2 Colunas
    col_esq, col_dir = st.columns(2)
    
    with col_esq:
        st.subheader("🎯 Problema a Resolver")
        st.write("""
        A **ausência de divulgação dos produtos em veículos de comunicação**, somada à dificuldade de acesso a ferramentas de gestão digital, restringe oportunidades econômicas — apesar da forte identidade própria de produção e do território. Além disso, informações públicas nem sempre são usadas de forma integrada para apoiar o planejamento sustentável.
        """)
        
        st.subheader("👥 Público Beneficiado")
        st.write("""
        Moradores e produtores da **Comunidade Quilombola Chácara do Buriti**, em Campo Grande (MS), com potencial de replicação em outras comunidades quilombolas de Mato Grosso do Sul.
        """)
        
        st.subheader("🤖 Papel da Inteligência Artificial")
        st.write("""
        A IA auxilia na organização e classificação de informações, elaboração de descrições de produtos, estratégias de divulgação e planejamento de ações sustentáveis. Todas as informações são **verificadas pela equipe e validadas pelos participantes**, respeitando a identidade cultural, os conhecimentos tradicionais e a privacidade dos envolvidos.
        """)

    with col_dir:
        st.subheader("💡 Solução Proposta")
        st.write("""
        O **EcoCidadania** integra dados públicos (indicadores organizados pelo **Observatório da Cidadania de Mato Grosso do Sul - OCMS**), inteligência artificial, gestão e comunicação em três frentes:
        1. **Mapeamento** de iniciativas produtivas locais;
        2. **Planejamento** de estratégias de valorização e sustentabilidade;
        3. **Vitrine digital** para divulgação de produtos, atividades econômicas e práticas sustentáveis.
        """)
        
        st.subheader("🌍 Impacto Esperado e Alinhamento ODS")
        st.write("""
        Ampliar a visibilidade das iniciativas comunitárias, valorizar os saberes tradicionais e incentivar o consumo responsável.
        * **ODS 12:** Consumo e Produção Responsáveis (Foco principal)
        * **ODS 8:** Trabalho Decente e Crescimento Econômico
        * **ODS 10:** Redução das Desigualdades
        """)

# --- ABA 1: ASSISTENTE (TEXTO E ÁUDIO) ---
with aba1:
    st.subheader("Tire dúvidas sobre manejo, receitas, dados do território ou história")
    
    col1, col2 = st.columns(2)
    with col1:
        pergunta_texto = st.text_input("Digite sua pergunta (ex: Quantos moradores vivem na Chácara do Buriti?):")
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

        with st.spinner("Consultando a base do EcoCidadania..."):
            try:
                texto_resposta, _ = consultar_ia_segura(client, conteudos, instrucao_sistema, temp=0.2)
                st.success("Resposta do Sistema:")
                st.write(texto_resposta)
            except Exception as erro:
                st.error(f"⚠️ {erro}")

# --- ABA 2: VITRINE DIGITAL & QR CODE ---
with aba2:
    st.subheader("Vitrine Digital, Rastreabilidade e Comunicação de Produtos")
    st.caption("Ferramenta para superar a barreira de divulgação dos produtos quilombolas nas feiras e mercados locais.")
    
    c1, c2, c3 = st.columns(3)
    produto = c1.text_input("Nome do Produto:", value="Pão Caseiro da Padaria Vó Arlinda")
    produtor = c2.text_input("Família / Produtor(a):", value="Associação das Mulheres - Chácara do Buriti")
    lote = c3.text_input("Data / Ponto de Venda:", value="Feira Agroecológica - Campo Grande/MS")
    
