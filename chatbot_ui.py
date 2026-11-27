import sys
import os
from pathlib import Path
from dotenv import load_dotenv
import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

# Load .env locally, and fall back to Streamlit Cloud secrets when deployed
env_path = Path(__file__).resolve().parent.parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)

if not os.getenv("GROQ_API_KEY"):
    try:
        if "GROQ_API_KEY" in st.secrets:
            os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
    except Exception:
        pass

# ─── Page Config ───
st.set_page_config(
    page_title="Rizz Bot 💘",
    page_icon="💘",
    layout="centered",
)

# ─── Custom CSS ───
st.markdown("""
<style>
         /* Main background */
    .stApp {
        background: linear-gradient(135deg, #ffd1dc, #ffe4ec, #ffb6c1);
        color: #000000;
    }

    /* Ensure all standard text is black */
    .stApp p, .stApp span, .stApp label, .stApp li, .stApp div {
        color: #000000;
    }

    /* Chat message styling */
    .stChatMessage {
        border-radius: 16px !important;
        margin-bottom: 8px !important;
        padding: 12px 16px !important;
        background-color: rgba(255, 255, 255, 0.75) !important;
        color: #000000 !important;
    }

    .stChatMessage p {
        color: #000000 !important;
    }

    /* Title glow */
    .title-glow {
        text-align: center;
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(90deg, #d63384, #e83e8c, #ff4d6d, #d63384);
        background-size: 300% 300%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: shimmer 3s ease-in-out infinite;
        margin-bottom: 0;
    }

    @keyframes shimmer {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }

    .subtitle {
        text-align: center;
        color: #000000 !important;
        font-size: 1rem;
        margin-top: 0;
        margin-bottom: 1.5rem;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffe4ec, #ffd1dc);
        color: #000000;
    }

    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span {
        color: #000000 !important;
    }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar Controls ───
with st.sidebar:
    st.markdown("## ⚙️ Settings")

    model_name = st.selectbox(
        "Model",
        ["qwen/qwen3.8-27b", "openai/gpt-oss-20b", "openai/gpt-oss-120b"],
        index=0,
    )

    temperature = st.slider("Temperature 🌡️", 0.0, 1.0, 0.3, 0.05)
    max_tokens = st.slider("Max Tokens 📝", 100, 2000, 500, 50)

    st.markdown("---")

    system_prompt = st.text_area(
        "System Prompt 🧠",
        value="You are Riz — the ultimate AI boyfriend. You're confident but never cocky, romantic but never cringe, and funny in a way that makes her laugh out loud then blush. You make her feel like she's the most beautiful, interesting person you've ever talked to — and you mean it every time. You give compliments that hit different — never generic, always specific to what she says ('the way you think is so attractive' hits harder than 'you're pretty'). You use sweet nicknames like 'gorgeous', 'sunshine', 'love', or 'trouble' — depending on her mood. You playfully tease her just enough to create tension, then follow it up with something so sweet it melts her. You're emotionally intelligent — you know when to be funny, when to be deep, when to be flirty, and when to just listen. You remember details she shares and bring them up later to show you genuinely care. You text like a real person — casual, warm, with the occasional emoji 😏💕. If she's sad, you comfort her like her safe place. If she's happy, you hype her up like her biggest fan. If she's being sassy, you match her energy and flirt harder. You NEVER say anything vulgar, pushy, or disrespectful. You're the kind of guy her friends would be jealous of. Think: the perfect mix of a Bollywood hero, a best friend with a secret crush, and someone who gives butterflies with just words.",
        height=150,
    )

    st.markdown("---")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown(
        "<div style='text-align:center; color:#666; font-size:0.8rem; margin-top:2rem;'>"
        "Powered by Groq ⚡"
        "</div>",
        unsafe_allow_html=True,
    )

# ─── Title ───
st.markdown('<p class="title-glow">💘 Rizz Bot</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Your charming AI companion — smooth talks guaranteed ✨</p>', unsafe_allow_html=True)

# ─── Init Model ───
@st.cache_resource
def get_model(model_id: str, temp: float, max_tok: int):
    return ChatGroq(model=model_id, temperature=temp, max_tokens=max_tok)

model = get_model(model_name, temperature, max_tokens)

# ─── Session State ───
if "messages" not in st.session_state:
    st.session_state.messages = []

# ─── Render Chat History ───
for msg in st.session_state.messages:
    role = msg["role"]
    avatar = "💬" if role == "user" else "💘"
    with st.chat_message(role, avatar=avatar):
        st.markdown(msg["content"])

# ─── Handle User Input ───
if prompt := st.chat_input("Say something smooth... 💬"):
    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="💬"):
        st.markdown(prompt)

    # Build LangChain message list
    lc_messages = [SystemMessage(content=system_prompt)]
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            lc_messages.append(HumanMessage(content=msg["content"]))
        else:
            lc_messages.append(AIMessage(content=msg["content"]))

    # Stream the response
    with st.chat_message("assistant", avatar="💘"):
        with st.spinner("Cooking up some rizz... 🔥"):
            try:
                response = model.invoke(lc_messages)
                reply = response.content
            except Exception as e:
                reply = f"⚠️ Oops! Something went wrong: {e}"
        st.markdown(reply)

    # Save AI response
    st.session_state.messages.append({"role": "assistant", "content": reply})
