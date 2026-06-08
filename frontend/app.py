import streamlit as st
import streamlit.components.v1
import requests
import uuid

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="AI Study Agent", page_icon="AI", layout="wide")

st.markdown("""
    <style>
    .stApp { background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); color: #f8fafc; }
    .stChatMessage { background: rgba(30, 41, 59, 0.8); border-radius: 12px; border: 1px solid rgba(255,255,255,0.08); }
    .stButton>button { border-radius: 10px; background: linear-gradient(90deg, #3b82f6, #2563eb); color: white; font-weight: bold; border: none; }
    .status-online { color: #10b981; font-weight: bold; }
    .status-offline { color: #ef4444; font-weight: bold; }
    .flashcard {
        background: linear-gradient(135deg, #1e3a5f, #1e293b);
        border: 1px solid #3b82f6;
        border-radius: 16px;
        padding: 32px;
        text-align: center;
        min-height: 160px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.1rem;
        margin: 10px 0;
    }
    .flashcard-front { color: #93c5fd; font-weight: bold; }
    .flashcard-back { color: #86efac; }
    .flashcard-topic { color: #94a3b8; font-size: 0.8rem; margin-top: 8px; }
    .attachment-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: #1e3a5f;
        border: 1px solid #3b82f6;
        border-radius: 20px;
        padding: 5px 14px;
        font-size: 0.85rem;
        color: #93c5fd;
    }
    [data-testid="stBottom"] {
        background: #0f172a !important;
        border-top: 1px solid #1e293b !important;
        padding-top: 6px !important;
    }
    [data-testid="stBottom"] [data-testid="stFileUploader"] section {
        min-height: unset !important;
        padding: 5px 12px !important;
        border: 1px dashed #334155 !important;
        border-radius: 8px !important;
        background: #1e293b !important;
    }
    [data-testid="stBottom"] [data-testid="stFileUploader"] section > div > span {
        font-size: 0.78rem !important;
        color: #64748b !important;
    }
    [data-testid="stBottom"] [data-testid="stFileUploader"] section small { display: none !important; }
    .block-container { padding-bottom: 160px !important; }
    </style>
""", unsafe_allow_html=True)

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "flashcard_index" not in st.session_state:
    st.session_state.flashcard_index = 0
if "flashcard_show_answer" not in st.session_state:
    st.session_state.flashcard_show_answer = False
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "chat"
if "pending_file" not in st.session_state:
    st.session_state.pending_file = None

with st.sidebar:
    st.title("AI Study Agent")
    st.caption(f"Session: {st.session_state.session_id[:8]}...")
    st.divider()

    try:
        status = requests.get(f"{BACKEND_URL}/status", timeout=3).json()
        st.markdown("Backend: <span class='status-online'>Online</span>", unsafe_allow_html=True)
        st.write(f"Docs in memory: **{status.get('docs_count', 0)}**")
        st.write(f"Active sessions: **{status.get('active_sessions', 0)}**")
    except Exception:
        st.markdown("Backend: <span class='status-offline'>Offline</span>", unsafe_allow_html=True)

    st.divider()
    st.subheader("Session")
    if st.button("New Conversation", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.chat_history = []
        st.session_state.flashcard_index = 0
        st.session_state.flashcard_show_answer = False
        st.session_state.pending_file = None
        st.rerun()
    if st.button("Clear Chat History", use_container_width=True):
        requests.post(f"{BACKEND_URL}/clear_session/{st.session_state.session_id}")
        st.session_state.chat_history = []
        st.rerun()

    st.divider()
    st.caption("Just chat naturally. Attach a file using the clip icon in the chat bar.")

st.title("AI Study Agent")
col_t1, col_t2, _ = st.columns([1, 1, 6])
with col_t1:
    if st.button("Chat", use_container_width=True):
        st.session_state.active_tab = "chat"
        st.rerun()
with col_t2:
    if st.button("Flashcards", use_container_width=True):
        st.session_state.active_tab = "flashcards"
        st.rerun()
st.markdown("---")

if st.session_state.active_tab == "chat":
    st.caption("Attach a file and ask anything — the agent figures out what to do.")

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if st.session_state.pending_file is not None:
        col_pill, col_x = st.columns([8, 1])
        with col_pill:
            st.markdown(
                f'<div class="attachment-pill">Attached: {st.session_state.pending_file.name}</div>',
                unsafe_allow_html=True
            )
        with col_x:
            if st.button("Remove", key="remove_file"):
                st.session_state.pending_file = None
                st.rerun()

    uploaded = st.file_uploader(
        "Attach a file",
        type=["pdf", "docx", "txt", "png", "jpg", "jpeg"],
        key="chat_file_uploader",
        label_visibility="collapsed",
    )
    if uploaded is not None and (
        st.session_state.pending_file is None
        or uploaded.name != st.session_state.pending_file.name
    ):
        st.session_state.pending_file = uploaded
        st.rerun()

    user_input = st.chat_input("Ask me anything — quiz, flashcards, explain, analyze...")

    st.components.v1.html("""
    <script>
    function moveUploaderToBottom() {
        const bottomBar = window.parent.document.querySelector('[data-testid="stBottom"]');
        const uploaders = window.parent.document.querySelectorAll('[data-testid="stFileUploader"]');
        if (!bottomBar || uploaders.length === 0) return;
        const uploader = uploaders[uploaders.length - 1];
        if (uploader.parentNode === bottomBar) return;
        uploader.style.padding = '4px 8px 0 8px';
        uploader.style.margin = '0';
        const section = uploader.querySelector('section');
        if (section) {
            section.style.padding = '4px 8px';
            section.style.minHeight = 'unset';
        }
        bottomBar.insertBefore(uploader, bottomBar.firstChild);
    }
    const interval = setInterval(() => {
        moveUploaderToBottom();
        const bottomBar = window.parent.document.querySelector('[data-testid="stBottom"]');
        const uploaders = window.parent.document.querySelectorAll('[data-testid="stFileUploader"]');
        if (bottomBar && uploaders.length > 0 && uploaders[uploaders.length - 1].parentNode === bottomBar) {
            clearInterval(interval);
        }
    }, 100);
    </script>
    """, height=0)

    if user_input is not None and user_input.strip():
        file = st.session_state.pending_file
        message = user_input.strip()

        if file is not None:
            with st.spinner(f"Uploading {file.name}..."):
                try:
                    res = requests.post(
                        f"{BACKEND_URL}/upload_document",
                        files={"file": (file.name, file.getvalue(), file.type)},
                        data={"session_id": st.session_state.session_id},
                        timeout=60,
                    )
                    data = res.json()
                    if res.status_code == 200:
                        notice = f"Uploaded **{file.name}** — {data['chunks_added']} sections stored. You can now ask questions about it."
                        if not message:
                            message = f"I uploaded '{file.name}'. Please summarize what it contains."
                    else:
                        notice = f"Upload failed: {data.get('detail', 'Unknown error')}"
                except Exception as e:
                    notice = f"Upload error: {e}"

            with st.chat_message("assistant"):
                st.markdown(notice)
            st.session_state.chat_history.append({"role": "assistant", "content": notice})
            st.session_state.pending_file = None

        with st.chat_message("user"):
            st.markdown(message)
        st.session_state.chat_history.append({"role": "user", "content": message})

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    res = requests.post(
                        f"{BACKEND_URL}/agent",
                        json={"session_id": st.session_state.session_id, "message": message},
                        timeout=60,
                    )
                    data = res.json()
                    ai_response = (
                        data["response"] if res.status_code == 200 and "response" in data
                        else f"Error: {data.get('detail', 'Unknown error.')}"
                    )
                except requests.exceptions.ConnectionError:
                    ai_response = "Cannot connect to the backend. Make sure it is running on port 8000."
                except Exception as e:
                    ai_response = f"Something went wrong: {str(e)}"
            st.markdown(ai_response)

        st.session_state.chat_history.append({"role": "assistant", "content": ai_response})

        if "Q:" in ai_response and "A:" in ai_response:
            st.info("Flashcards were generated. Switch to the Flashcards tab to study them.")

        st.rerun()

elif st.session_state.active_tab == "flashcards":
    st.caption("Flashcards are created automatically when you ask the agent to make them.")

    try:
        fc_res = requests.get(f"{BACKEND_URL}/flashcards/{st.session_state.session_id}", timeout=5)
        cards = fc_res.json().get("flashcards", [])
    except Exception:
        cards = []

    if not cards:
        st.info("No flashcards yet. Go to Chat and say something like: make flashcards on Python.")
    else:
        total = len(cards)
        idx = st.session_state.flashcard_index % total
        card = cards[idx]

        st.markdown(f"Card {idx + 1} of {total} — Topic: {card.get('topic', 'General')}")
        st.progress((idx + 1) / total)

        if not st.session_state.flashcard_show_answer:
            st.markdown(f"""
                <div class="flashcard flashcard-front">{card['front']}</div>
                <div class="flashcard-topic">Click Show Answer to reveal</div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
                <div class="flashcard flashcard-front">{card['front']}</div>
                <div class="flashcard flashcard-back">{card['back']}</div>
            """, unsafe_allow_html=True)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            if st.button("Previous"):
                st.session_state.flashcard_index = (idx - 1) % total
                st.session_state.flashcard_show_answer = False
                st.rerun()
        with col2:
            label = "Hide Answer" if st.session_state.flashcard_show_answer else "Show Answer"
            if st.button(label):
                st.session_state.flashcard_show_answer = not st.session_state.flashcard_show_answer
                st.rerun()
        with col3:
            if st.button("Next"):
                st.session_state.flashcard_index = (idx + 1) % total
                st.session_state.flashcard_show_answer = False
                st.rerun()
        with col4:
            if st.button("Clear Cards"):
                requests.delete(f"{BACKEND_URL}/flashcards/{st.session_state.session_id}")
                st.session_state.flashcard_index = 0
                st.session_state.flashcard_show_answer = False
                st.rerun()

        st.divider()
        with st.expander("View All Flashcards"):
            for i, c in enumerate(cards):
                st.markdown(f"**{i+1}. Q:** {c['front']}")
                st.markdown(f"**A:** {c['back']}")
                st.markdown("---")
