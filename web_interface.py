"""Web demo for the existing e-bike chatbot.

Run from the project root:
    python -m streamlit run web_interface.py
"""

from __future__ import annotations

from uuid import uuid4

import streamlit as st


st.set_page_config(
    page_title="E-bike Retail Assistant",
    page_icon="🚲",
    layout="centered",
    initial_sidebar_state="expanded",
)

# Minimal styling; works without external images, fonts, or CSS files.
st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; padding-bottom: 2rem;}
    div[data-testid="stChatMessage"] {border-radius: 0.85rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


def initialize_session() -> None:
    """Create independent conversation state for each browser session."""
    if "ebike_session_id" not in st.session_state:
        st.session_state.ebike_session_id = uuid4().hex
    if "ebike_messages" not in st.session_state:
        st.session_state.ebike_messages = []


def new_conversation() -> None:
    """Start a new LangGraph thread; never reuse the old thread_id."""
    st.session_state.ebike_session_id = uuid4().hex
    st.session_state.ebike_messages = []


def show_diagnostics(data: dict) -> None:
    """Display the official interface fields only when requested."""
    if not data:
        return
    with st.expander("Technical details", expanded=False):
        tools = data.get("tools_called") or []
        st.write("**Tools called:**", ", ".join(map(str, tools)) if tools else "None")
        st.write("**Recommendation:**", data.get("recommendation") or "None")
        st.write("**Warranty decision:**", data.get("warranty_decision") or "None")
        st.write("**Escalation required:**", bool(data.get("escalated", False)))
        if data.get("escalation_reason"):
            st.write("**Escalation reason:**", data["escalation_reason"])
        st.write("**Refused:**", bool(data.get("refused", False)))
        with st.expander("Case facts", expanded=False):
            st.json(data.get("case_facts") or {})


initialize_session()

with st.sidebar:
    st.header("E-bike Assistant")
    st.caption("Sales & after-sales support demo")
    if st.button("＋ New conversation", type="primary", use_container_width=True):
        new_conversation()
        st.rerun()
    show_debug = st.toggle("Show technical details", value=False)
    st.divider()
    st.caption("A new conversation creates a new session; previous chat history is no longer displayed.")

st.title("E-bike Retail Assistant")
st.caption("Ask about choosing a bike, an order, a warranty or a repair.")

if not st.session_state.ebike_messages:
    st.info(
        "Welcome! Tell me what you need. For example: "
        "‘I need a bike for commuting in Brussels, budget €2,000.’"
    )

for item in st.session_state.ebike_messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
        if show_debug and item["role"] == "assistant":
            show_diagnostics(item.get("diagnostics", {}))

user_text = st.chat_input("Write your message…")

if user_text and user_text.strip():
    user_text = user_text.strip()
    st.session_state.ebike_messages.append({"role": "user", "content": user_text})
    with st.chat_message("user"):
        st.markdown(user_text)

    with st.chat_message("assistant"):
        with st.spinner("Checking your request…"):
            try:
                from bot import chat

                result = chat(st.session_state.ebike_session_id, user_text)
                if not isinstance(result, dict):
                    raise TypeError("your_bot.chat must return a dictionary.")
                reply = str(result.get("reply") or "No response was returned by the chatbot.")
            except Exception as exc:
                st.error("The chatbot could not complete this request.")
                st.caption(f"Details: {type(exc).__name__}: {exc}")
                # Keep the user's text visible, but do not invent a chatbot answer.
            else:
                st.markdown(reply)
                st.session_state.ebike_messages.append(
                    {"role": "assistant", "content": reply, "diagnostics": result}
                )
                if show_debug:
                    show_diagnostics(result)