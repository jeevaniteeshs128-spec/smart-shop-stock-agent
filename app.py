import streamlit as st
from google.api_core.exceptions import GoogleAPIError
from httpx import HTTPError

from agent_core import STEP_LIMIT, run_agent_turn
from langchain_core.messages import AIMessage, HumanMessage


st.set_page_config(page_title="Smart Shop Stock Agent", layout="wide")
st.title("Smart Shop Stock Agent")
st.caption("Ask questions about the fictional shop inventory. The agent can inspect stock and draft reorder notes, but never changes or sends anything.")

with st.sidebar:
    st.header("Agent setup")
    api_key = st.text_input(
        "Gemini API key",
        type="password",
        help="Used for this session only. It is not stored in the project.",
    )
    st.caption(f"The agent is limited to {STEP_LIMIT} model steps per answer.")
    if st.button("Clear chat", use_container_width=True):
        st.session_state["history"] = []
        st.session_state["turns"] = []
        st.rerun()

if "history" not in st.session_state:
    st.session_state["history"] = []
if "turns" not in st.session_state:
    st.session_state["turns"] = []

for turn in st.session_state["turns"]:
    with st.chat_message("user"):
        st.write(turn["question"])
    with st.chat_message("assistant"):
        st.write(turn["answer"])
        with st.expander("Agent Steps", expanded=False):
            for entry in turn["trace"]:
                if entry["type"] == "tool":
                    st.markdown(f"**Tool: `{entry['name']}`**")
                    st.code(entry["result"], language="text")
                else:
                    st.write(entry["message"])
            if turn["warning"]:
                st.warning(turn["warning"])

question = st.chat_input("Ask about stock, sales, or reordering")
if question:
    with st.chat_message("user"):
        st.write(question)

    if not api_key.strip():
        st.error("Enter your Gemini API key in the sidebar to start a conversation.")
    else:
        with st.chat_message("assistant"):
            with st.spinner("Checking the inventory..."):
                try:
                    response = run_agent_turn(
                        api_key=api_key.strip(),
                        conversation_history=st.session_state["history"],
                        user_input=question,
                    )
                except (GoogleAPIError, HTTPError, ValueError, RuntimeError) as exc:
                    st.error(
                        "The agent could not complete this request. Check that the Gemini API key is valid, "
                        "that the model is available to your account, and that you are online."
                    )
                    st.caption(f"Details: {exc}")
                    st.stop()

            st.write(response["answer"])
            with st.expander("Agent Steps", expanded=True):
                for entry in response["trace"]:
                    if entry["type"] == "tool":
                        st.markdown(f"**Tool: `{entry['name']}`**")
                        st.code(entry["result"], language="text")
                    else:
                        st.write(entry["message"])
                if response["warning"]:
                    st.warning(response["warning"])

        st.session_state["history"].extend(
            [HumanMessage(content=question), AIMessage(content=response["answer"])]
        )
        st.session_state["turns"].append(
            {
                "question": question,
                "answer": response["answer"],
                "trace": response["trace"],
                "warning": response["warning"],
            }
        )
