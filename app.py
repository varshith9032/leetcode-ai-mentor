"""Streamlit entrypoint: LeetCode AI Mentor powered by Gemini."""

from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from llm import MentorAPIError, chat_model, mentor_reply
from mentor import LANGUAGES, MODE_HELP, MODE_NAMES, format_problem, mode_instruction

load_dotenv()

st.set_page_config(page_title="LeetCode AI Mentor", page_icon="🧠", layout="wide")


def _api_key() -> str:
    env_key = (os.environ.get("GOOGLE_API_KEY") or "").strip()
    if env_key:
        return env_key
    try:
        return (st.secrets.get("GOOGLE_API_KEY") or "").strip()
    except Exception:
        return ""


def _init_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "mode" not in st.session_state:
        st.session_state.mode = "Hint"


def _clear_chat():
    st.session_state.messages = []


def _history_pairs() -> list[tuple[str, str]]:
    prior = st.session_state.messages
    hist: list[tuple[str, str]] = []
    for i in range(0, len(prior) - 1, 2):
        if prior[i]["role"] == "user" and prior[i + 1]["role"] == "assistant":
            hist.append((prior[i]["content"], prior[i + 1]["content"]))
    return hist


def main():
    _init_session()
    st.title("LeetCode AI Mentor")
    st.caption(f"Gemini ({chat_model()}) · hints & teaching, not answer dumps")

    api_key = _api_key()
    if not api_key:
        st.warning("Set `GOOGLE_API_KEY` in `.env` or `.streamlit/secrets.toml` (see `.env.example`).")

    with st.sidebar:
        st.subheader("Problem")
        title = st.text_input("Title", placeholder="Two Sum")
        difficulty = st.selectbox("Difficulty", ["", "Easy", "Medium", "Hard"], index=0)
        tags = st.text_input("Tags", placeholder="array, hash-table")
        description = st.text_area(
            "Description",
            height=140,
            placeholder="Paste the LeetCode problem statement…",
        )
        examples = st.text_area("Examples", height=80, placeholder="Input: … Output: …")
        constraints = st.text_area("Constraints", height=60, placeholder="1 <= n <= 10^5")

        st.divider()
        st.subheader("Session")
        mode = st.radio("Mentor mode", MODE_NAMES, index=MODE_NAMES.index(st.session_state.mode))
        st.caption(MODE_HELP.get(mode, ""))
        st.session_state.mode = mode
        language = st.selectbox("Code language", LANGUAGES)
        user_code = st.text_area(
            "Your code (optional)",
            height=180,
            placeholder="Paste your attempt for Review / Debug modes…",
        )
        if st.button("Clear chat"):
            _clear_chat()

    problem_block = format_problem(
        title=title,
        description=description,
        difficulty=difficulty,
        tags=tags,
        examples=examples,
        constraints=constraints,
    )

    if not description.strip() and not title.strip():
        st.info("Add a problem title or description in the sidebar to start mentoring.")

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    placeholder = {
        "Understand": "What does this problem ask me to do?",
        "Hint": "I'm stuck — give me a small hint.",
        "Approach": "What approach should I consider?",
        "Complexity": "What's the time and space complexity?",
        "Review": "Please review my code in the sidebar.",
        "Debug": "My solution fails on some cases — help me debug.",
    }
    if prompt := st.chat_input(placeholder.get(mode, "Ask your mentor…")):
        if not api_key:
            st.error("Missing GOOGLE_API_KEY.")
            return
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Thinking…"):
                try:
                    reply = mentor_reply(
                        mode_instruction=mode_instruction(mode),
                        user_message=prompt,
                        problem_block=problem_block,
                        api_key=api_key,
                        history=_history_pairs(),
                        user_code=user_code,
                        language=language,
                    )
                except MentorAPIError as e:
                    reply = f"**API error:** {e}"
                    st.error(str(e))
            st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
