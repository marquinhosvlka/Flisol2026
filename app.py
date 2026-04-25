import streamlit as st
import requests
import json
from PyPDF2 import PdfReader
from io import BytesIO
GROQ_KEY = "key"
API_URL = "https://api.groq.com/openai/v1/chat/completions"
HEADERS = {"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"}
st.set_page_config(page_title="FLISOL Chat", page_icon="🤖", layout="wide")
st.title("🤖 FLISOL Chat — Open Source + IA")
if "msgs" not in st.session_state:
    st.session_state.msgs = []
with st.sidebar:
    st.header("📄 Base de Conhecimento")
    pdf = st.file_uploader("Suba um PDF", type=["pdf"])
    contexto = ""
    if pdf:
        leitor = PdfReader(BytesIO(pdf.read()))
        for pag in leitor.pages:
            contexto += pag.extract_text() or ""
        st.success(f"✅ {pdf.name} carregado!")
for msg in st.session_state.msgs:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
if prompt := st.chat_input("Digite sua pergunta... (Enter para enviar)"):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.msgs.append({"role": "user", "content": prompt})
    mensagens = st.session_state.msgs.copy()
    if contexto:
        mensagens.insert(0, {"role": "system", "content": f"Responda com base neste documento:\n{contexto[:4000]}"})
    with st.chat_message("assistant"):
        resposta, area = "", st.empty()
        with requests.post(API_URL, headers=HEADERS, json={"model": "llama-3.3-70b-versatile", "messages": mensagens, "stream": True}, stream=True) as r:
            for linha in r.iter_lines():
                if linha and linha != b"data: [DONE]":
                    token = json.loads(linha.decode().replace("data: ", "")).get("choices",[{}])[0].get("delta",{}).get("content","")
                    resposta += token
                    area.markdown(resposta + "▌")
        area.markdown(resposta)
    st.session_state.msgs.append({"role": "assistant", "content": resposta})