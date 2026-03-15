import streamlit as st
from Backend import chatbot
from langchain_core.messages import HumanMessage

# ─────────────────────────────────────────────
# Step 1: Page config — must be the FIRST Streamlit call
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="AI Chat",
    page_icon="✦",
    layout="centered",
)

# ─────────────────────────────────────────────
# Step 2: Inject custom CSS for a beautiful dark UI
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Global reset ── */
html, body, [data-testid="stAppViewContainer"] {
    background: #0a0a0f !important;
    font-family: 'DM Sans', sans-serif;
    color: #e8e6e1;
}

[data-testid="stHeader"] { background: transparent !important; }

/* ── Hide default Streamlit footer / toolbar ── */
#MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden; }

/* ── App container ── */
[data-testid="stAppViewContainer"] > .main {
    padding: 0 !important;
}
.block-container {
    max-width: 780px;
    margin: 0 auto;
    padding: 2rem 1.5rem 6rem !important;
}

/* ── Title bar ── */
.chat-header {
    text-align: center;
    padding: 2.5rem 0 1.5rem;
    border-bottom: 1px solid #1e1e2e;
    margin-bottom: 2rem;
}
.chat-header h1 {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: 2rem;
    letter-spacing: -0.03em;
    background: linear-gradient(135deg, #c9b8ff 0%, #7ee8fa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}
.chat-header p {
    font-size: 0.82rem;
    color: #555570;
    margin-top: 0.3rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

/* ── Chat bubbles ── */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    padding: 0.4rem 0 !important;
}

/* User bubble */
[data-testid="stChatMessage"][data-testid*="user"] .stChatMessageContent,
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) .stChatMessageContent {
    background: linear-gradient(135deg, #2d1f5e, #1a1a3e) !important;
    border: 1px solid #3d2f7e !important;
    border-radius: 18px 18px 4px 18px !important;
    padding: 0.9rem 1.2rem !important;
    color: #ddd6ff !important;
}

/* Assistant bubble */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) .stChatMessageContent {
    background: #13131f !important;
    border: 1px solid #1e1e30 !important;
    border-radius: 18px 18px 18px 4px !important;
    padding: 0.9rem 1.2rem !important;
    color: #c8c6d4 !important;
}

/* Avatar icons */
[data-testid="chatAvatarIcon-user"] {
    background: linear-gradient(135deg, #7c3aed, #4f46e5) !important;
    border-radius: 50% !important;
}
[data-testid="chatAvatarIcon-assistant"] {
    background: linear-gradient(135deg, #0ea5e9, #06b6d4) !important;
    border-radius: 50% !important;
}

/* ── Chat input box ── */
[data-testid="stChatInput"] {
    background: #111120 !important;
    border: 1px solid #2a2a45 !important;
    border-radius: 16px !important;
    box-shadow: 0 0 30px rgba(124, 58, 237, 0.08) !important;
}
[data-testid="stChatInput"] textarea {
    color: #e8e6f0 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.95rem !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: #3a3a55 !important;
}
[data-testid="stChatInputSubmitButton"] svg {
    fill: #7c3aed !important;
}

/* ── Divider between messages ── */
hr { border-color: #1a1a2e; }

/* ── Spinner ── */
[data-testid="stSpinner"] { color: #7c3aed !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #0a0a0f; }
::-webkit-scrollbar-thumb { background: #2a2a45; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Step 3: Header
# ─────────────────────────────────────────────
st.markdown("""
<div class="chat-header">
    <h1>✦ AI Assistant</h1>
    <p>Made by Raunak Dwivedi · Using Langchain</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Step 4: Fixed thread config for conversation memory
# (FIX: thread_1 was undefined — use a string literal)
# ─────────────────────────────────────────────
CONFIG = {"configurable": {"thread_id": "thread_1"}}

# ─────────────────────────────────────────────
# Step 5: Initialize message history in session state
# (session_state persists across reruns — regular vars don't)
# ─────────────────────────────────────────────
if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

# ─────────────────────────────────────────────
# Step 6: Render existing conversation history
# Each message is stored as {'role': ..., 'content': ...}
# ─────────────────────────────────────────────
for message in st.session_state["message_history"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])  # markdown > text (supports bold, lists, etc.)

# ─────────────────────────────────────────────
# Step 7: Chat input widget at the bottom
# (FIX: removed typo "Babby" from placeholder)
# ─────────────────────────────────────────────
user_input = st.chat_input("Ask me anything...")

# ─────────────────────────────────────────────
# Step 8: Handle new user message
# ─────────────────────────────────────────────
if user_input:

    # 8a. Save user message to history
    st.session_state["message_history"].append({"role": "user", "content": user_input})

    # 8b. Display user message immediately
    with st.chat_message("user"):
        st.markdown(user_input)

    # 8c. Call backend with a loading spinner
    # (FIX: was chatbot.invokechatbot.invoke — removed duplicate .invokechatbot)
    with st.spinner("Thinking..."):
        response = chatbot.invoke(
            {"messages": [HumanMessage(content=user_input)]},
            config=CONFIG
        )

    # 8d. Extract AI reply from last message in response
    ai_message = response["messages"][-1].content

    # 8e. Save and display AI response
    st.session_state["message_history"].append({"role": "assistant", "content": ai_message})
    with st.chat_message("assistant"):
        st.markdown(ai_message)