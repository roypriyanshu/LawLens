# import os
# import json
# import time
# from typing import List, Dict, Tuple
# import streamlit as st
# from dotenv import load_dotenv
# import openai
# import pandas as pd
# import re

# # Load .env if present
# load_dotenv()

# # Config
# DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")  # change as needed
# LOG_FILE = "logs/queries.csv"
# DATA_FILE = "data/law_sections.json"
# MAX_SNIPPETS = 3  # how many relevant law snippets to append to prompt

# # Ensure log folder exists
# os.makedirs("logs", exist_ok=True)
# os.makedirs("data", exist_ok=True)

# # Utility functions
# def load_law_data(path: str) -> List[Dict]:
#     """
#     Load the local law dataset (a list of dicts with keys: domain, section_no, title, text)
#     """
#     if not os.path.exists(path):
#         return []
#     with open(path, "r", encoding="utf-8") as f:
#         return json.load(f)

# def simple_retrieve(query: str, data: List[Dict], domain: str = None, top_k: int = 3) -> List[Dict]:
#     """
#     Simple retrieval based on keyword overlap. Returns up to top_k matching law sections.
#     This is a placeholder for later embedding-based retrieval (FAISS/Chroma).
#     """
#     if not data:
#         return []
#     q = query.lower()
#     scores = []
#     for item in data:
#         if domain and item.get("domain", "").lower() != domain.lower():
#             continue
#         text = (item.get("title","") + " " + item.get("text","")).lower()
#         # measure overlap of words
#         q_words = set(re.findall(r"\w+", q))
#         text_words = set(re.findall(r"\w+", text))
#         score = len(q_words & text_words)
#         scores.append((score, item))
#     scores.sort(key=lambda x: x[0], reverse=True)
#     # filter out zero scores and return top_k
#     out = [it for sc, it in scores if sc > 0][:top_k]
#     return out

# def build_prompt(question: str, snippets: List[Dict]) -> str:
#     """
#     Construct a user/system prompt to send to the LLM.
#     """
#     system_msg = (
#         "You are an expert in Indian law and a clear explainer for students and laypeople. "
#         "When you quote legal sections, be precise and concise. If you are not sure of the exact "
#         "statute, be honest and recommend the user to consult a qualified lawyer. "
#         "Do not provide legal advice that replaces a lawyer; you can provide explanations and common-sense next steps."
#     )
#     # Begin prompt
#     prompt = system_msg + "\n\n"
#     if snippets:
#         prompt += "The following legal sections may be relevant:\n"
#         for s in snippets:
#             prompt += f"- {s.get('section_no','')}: {s.get('title','')}\n  {s.get('text','')}\n\n"
#         prompt += "Use the above sections as context when answering the user's question.\n\n"
#     prompt += f"User question: {question}\n\nAnswer (clear, step-by-step if appropriate):"
#     return prompt

# def call_openai_chat(prompt: str, model: str = DEFAULT_MODEL, api_key: str = None, max_tokens: int = 800) -> str:
#     """
#     Call OpenAI ChatCompletion API (Chat Completions). Swap this function if you want to use another provider.
#     """
#     if api_key:
#         openai.api_key = api_key
#     # messages style used for ChatCompletion endpoints
#     messages = [
#         {"role": "system", "content": "You are an expert in Indian law and a clear explainer."},
#         {"role": "user", "content": prompt}
#     ]
#     response = openai.ChatCompletion.create(
#         model=model,
#         messages=messages,
#         max_tokens=max_tokens,
#         temperature=0.2,
#         n=1
#     )
#     try:
#         text = response["choices"][0]["message"]["content"].strip()
#     except Exception:
#         text = str(response)
#     return text

# def log_query(question: str, domain: str, retrieved: List[Dict], answer: str):
#     row = {
#         "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
#         "question": question,
#         "domain": domain,
#         "retrieved_ids": "|".join([r.get("section_no","") for r in retrieved]),
#         "answer_preview": answer[:250].replace("\n"," "),
#     }
#     df = pd.DataFrame([row])
#     if os.path.exists(LOG_FILE):
#         df.to_csv(LOG_FILE, mode="a", index=False, header=False)
#     else:
#         df.to_csv(LOG_FILE, index=False)

# def sanitize_input(text: str) -> str:
#     return text.strip()

# # Streamlit UI
# st.set_page_config(page_title="LexiAssist — Law Query Assistant", layout="centered")
# st.title("⚖️ LexiAssist — Law Query Assistant (API version)")

# # Sidebar for API key and settings
# st.sidebar.header("Settings & API")
# use_env_key = st.sidebar.checkbox("Use OPENAI_API_KEY from environment/.env", value=True)
# if not use_env_key:
#     api_key_input = st.sidebar.text_input("OpenAI API Key", type="password")
# else:
#     api_key_input = os.getenv("OPENAI_API_KEY", "")

# model_choice = st.sidebar.text_input("Model name", value=os.getenv("OPENAI_MODEL", DEFAULT_MODEL))
# st.sidebar.markdown("**Data & Retrieval**")
# st.sidebar.markdown("Local law file: `data/law_sections.json`")
# use_local_context = st.sidebar.checkbox("Append local law snippets to prompt", value=True)

# # Load law data
# law_data = load_law_data(DATA_FILE)

# # Main UI
# col1, col2 = st.columns([4,1])
# with col1:
#     question = st.text_area("Ask your legal question (Indian law)", height=140, placeholder="e.g. What is the punishment for theft? What sections apply for corporate fraud?")
# with col2:
#     domain = st.selectbox("Law Domain", options=["Any","Criminal","Corporate","Civil","Constitution"], index=0)

# if st.button("Ask LexiAssist"):
#     question = sanitize_input(question)
#     if not question:
#         st.warning("Please enter a legal question first.")
#     else:
#         st.info("Processing... (this may take a few seconds)")
#         # Retrieve simple local snippets if enabled
#         snippets = []
#         if use_local_context and law_data:
#             d = None if domain == "Any" else domain
#             snippets = simple_retrieve(question, law_data, domain=d, top_k=MAX_SNIPPETS)
#         else:
#             snippets = []
#         # Build prompt
#         prompt = build_prompt(question, snippets)
#         # Call API
#         try:
#             answer = call_openai_chat(prompt, model=model_choice, api_key=api_key_input)
#         except Exception as e:
#             st.error(f"API call failed: {e}")
#             answer = ""
#         # Display results
#         st.subheader("Answer")
#         if answer:
#             st.success(answer)
#         else:
#             st.write("No answer returned.")
#         if snippets:
#             st.subheader("Relevant Local Law Sections (from data)")
#             for s in snippets:
#                 st.markdown(f"**{s.get('section_no','')} — {s.get('title','')}**")
#                 st.write(s.get("text",""))
#         # Log
#         log_query(question, domain, snippets, answer)

# # Show recent queries
# if st.checkbox("Show recent queries (log)"):
#     if os.path.exists(LOG_FILE):
#         df_log = pd.read_csv(LOG_FILE)
#         st.dataframe(df_log.tail(20))
#     else:
#         st.write("No queries logged yet.")
import os
import json
import time
from typing import List, Dict, Tuple
import streamlit as st
from dotenv import load_dotenv
from groq import Groq # Changed from 'openai' to 'groq'
import pandas as pd
import re

# Load .env if present
load_dotenv()

# Config
# Updated default model for Groq: using the currently supported Llama 3.1 8B model name.
DEFAULT_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
LOG_FILE = "logs/queries.csv"
DATA_FILE = "data/law_sections.json"
MAX_SNIPPETS = 3 # how many relevant law snippets to append to prompt
# NOTE: The non-breaking space between '3' and '#' has been replaced with a standard space.

# Ensure log folder exists
os.makedirs("logs", exist_ok=True)
os.makedirs("data", exist_ok=True)

# Utility functions
def load_law_data(path: str) -> List[Dict]:
    """
    Load the local law dataset (a list of dicts with keys: domain, section_no, title, text)
    """
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def simple_retrieve(query: str, data: List[Dict], domain: str = None, top_k: int = 3) -> List[Dict]:
    """
    Simple retrieval based on keyword overlap. Returns up to top_k matching law sections.
    This is a placeholder for later embedding-based retrieval (FAISS/Chroma).
    """
    if not data:
        return []
    q = query.lower()
    scores = []
    for item in data:
        if domain and item.get("domain", "").lower() != domain.lower():
            continue
        text = (item.get("title","") + " " + item.get("text","")).lower()
        # measure overlap of words
        q_words = set(re.findall(r"\w+", q))
        text_words = set(re.findall(r"\w+", text))
        score = len(q_words & text_words)
        scores.append((score, item))
    scores.sort(key=lambda x: x[0], reverse=True)
    # filter out zero scores and return top_k
    out = [it for sc, it in scores if sc > 0][:top_k]
    return out

def build_prompt(question: str, snippets: List[Dict]) -> str:
    """
    Construct a user/system prompt to send to the LLM.
    """
    system_msg = (
        "You are an expert in Indian law and a clear explainer for students and laypeople. "
        "When you quote legal sections, be precise and concise. If you are not sure of the exact "
        "statute, be honest and recommend the user to consult a qualified lawyer. "
        "Do not provide legal advice that replaces a lawyer; you can provide explanations and common-sense next steps."
    )
    # Begin prompt
    prompt = system_msg + "\n\n"
    if snippets:
        prompt += "The following legal sections may be relevant:\n"
        for s in snippets:
            prompt += f"- {s.get('section_no','')}: {s.get('title','')}\n  {s.get('text','')}\n\n"
        prompt += "Use the above sections as context when answering the user's question.\n\n"
    prompt += f"User question: {question}\n\nAnswer (clear, step-by-step if appropriate):"
    return prompt

# Refactored function to use Groq API
def call_groq_chat(prompt: str, model: str = DEFAULT_MODEL, api_key: str = None, max_tokens: int = 800) -> str:
    """
    Call Groq ChatCompletion API.
    """
    try:
        # Initialize Groq client
        client = Groq(api_key=api_key)
        
        # messages style used for ChatCompletion endpoints
        messages = [
            {"role": "system", "content": "You are an expert in Indian law and a clear explainer."},
            {"role": "user", "content": prompt}
        ]
        
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=0.2,
            n=1
        )
        
        # Accessing response content for Groq client
        text = response.choices[0].message.content.strip()
        
    except Exception as e:
        # Catch Groq-specific exceptions or other network issues
        print(f"Groq API call failed: {e}")
        text = f"API Error: {e}"
        
    return text

def log_query(question: str, domain: str, retrieved: List[Dict], answer: str):
    row = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "question": question,
        "domain": domain,
        "retrieved_ids": "|".join([r.get("section_no","") for r in retrieved]),
        "answer_preview": answer[:250].replace("\n"," "),
    }
    df = pd.DataFrame([row])
    if os.path.exists(LOG_FILE):
        df.to_csv(LOG_FILE, mode="a", index=False, header=False)
    else:
        df.to_csv(LOG_FILE, index=False)

def sanitize_input(text: str) -> str:
    return text.strip()

# Streamlit UI
st.set_page_config(page_title="LawLens — Law Query Assistant", layout="centered")
st.title("⚖️ LawLens — Law Query Assistant") # Title updated

# Sidebar for API key and settings
st.sidebar.header("Settings & API")
# Changed variable name and label to reference Groq
use_env_key = st.sidebar.checkbox("Use GROQ_API_KEY from environment/.env", value=True)
if not use_env_key:
    # Changed label to reference Groq
    api_key_input = st.sidebar.text_input("Groq API Key", type="password")
else:
    # Changed environment variable to check for GROQ_API_KEY
    api_key_input = os.getenv("GROQ_API_KEY", "")

# Changed variable name and label to reference Groq model
model_choice = st.sidebar.text_input("Groq Model name", value=os.getenv("GROQ_MODEL", DEFAULT_MODEL))
st.sidebar.markdown("**Data & Retrieval**")
st.sidebar.markdown("Local law file: `data/law_sections.json`")
use_local_context = st.sidebar.checkbox("Append local law snippets to prompt", value=True)

# Load law data
law_data = load_law_data(DATA_FILE)

# Main UI
col1, col2 = st.columns([4,1])
with col1:
    question = st.text_area("Ask your legal question (Indian law)", height=140, placeholder="e.g. What is the punishment for theft? What sections apply for corporate fraud?")
with col2:
    domain = st.selectbox("Law Domain", options=["Any","Criminal","Corporate","Civil","Constitution"], index=0)

if st.button("Ask LexiAssist"):
    question = sanitize_input(question)
    if not question:
        st.warning("Please enter a legal question first.")
    # Check for API key before proceeding
    elif not api_key_input:
        st.error("Please provide a Groq API Key.")
    else:
        st.info("Processing... (this may take a few seconds)")
        # Retrieve simple local snippets if enabled
        snippets = []
        if use_local_context and law_data:
            d = None if domain == "Any" else domain
            snippets = simple_retrieve(question, law_data, domain=d, top_k=MAX_SNIPPETS)
        else:
            snippets = []
        # Build prompt
        prompt = build_prompt(question, snippets)
        # Call Groq API
        try:
            # Changed function call
            answer = call_groq_chat(prompt, model=model_choice, api_key=api_key_input)
        except Exception as e:
            st.error(f"API call failed: {e}")
            answer = ""
        # Display results
        st.subheader("Answer")
        if answer and not answer.startswith("API Error:"):
            st.success(answer)
        elif answer.startswith("API Error:"):
             st.error(answer)
        else:
            st.write("No answer returned.")
            
        if snippets:
            st.subheader("Relevant Local Law Sections (from data)")
            for s in snippets:
                st.markdown(f"**{s.get('section_no','')} — {s.get('title','')}**")
                st.write(s.get("text",""))
        # Log
        log_query(question, domain, snippets, answer)

# Show recent queries
if st.checkbox("Show recent queries (log)"):
    if os.path.exists(LOG_FILE):
        df_log = pd.read_csv(LOG_FILE)
        st.dataframe(df_log.tail(20))
    else:
        st.write("No queries logged yet.")
