import streamlit as st
from . import common
from ..modules.academic_assistant import answer

EXAMPLES = ["What are the graduation requirements for AI?", "What are the prerequisites for AI.414?",
            "How many credit hours do I have remaining?", "What courses can I register for next semester?",
            "What is the difference between AI, CS, and IS?", "Why am I not eligible for AI.466?"]

def render(kb):
    st.title("Academic Knowledge Assistant")
    st.caption("Answers come only from the knowledge base and the inference engine. No text-generating model is used.")
    sid = common.require("student")["id"]
    s = common.db().get(sid)
    if s and s["program"] not in kb.programs:
        s = None
    term = st.selectbox("Next term", ["Fall", "Spring"])
    picked = st.selectbox("Example questions", ["(type your own below)"] + EXAMPLES)
    ask_example = st.button("Ask the example", disabled=picked.startswith("("))
    typed = st.chat_input("Ask an academic question")
    question = typed or (picked if ask_example else None)
    history = st.session_state.setdefault("chat", [])
    if question:
        r = answer(kb, question, s, term)
        history.append((question, r))
    for q, r in history:
        with st.chat_message("user"):
            st.text(q)
        with st.chat_message("assistant"):
            if r["found"]:
                st.markdown(r["answer"].replace("\n", "  \n"))
                st.caption(f"Source: {r['source']} ")
            else:
                st.warning(r["answer"])
    if history and st.button("Clear conversation"):
        history.clear()
        st.rerun()
