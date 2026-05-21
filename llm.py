"""Gemini mentor for LeetCode-style problems."""

from __future__ import annotations

import os
import re

import google.generativeai as genai
from google.api_core import exceptions as google_exceptions

DEFAULT_MODEL = "gemini-2.5-flash"
FALLBACK_MODELS = (
    "gemini-2.5-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.0-flash",
    "gemini-flash-latest",
)

_BASE = (
    "You are an expert LeetCode mentor. Teach problem-solving skills; do not merely give answers. "
    "Use clear structure with short sections. Prefer pseudocode over full production code unless "
    "the user explicitly asks for implementation or is in Review mode. "
    "When the user names a language, use that language for any code snippets."
)


class MentorAPIError(Exception):
    """User-facing Gemini API failure."""


def chat_model() -> str:
    return (os.environ.get("GEMINI_MODEL") or DEFAULT_MODEL).strip() or DEFAULT_MODEL


def models_to_try() -> list[str]:
    primary = chat_model()
    seen: set[str] = set()
    ordered: list[str] = []
    for name in (primary, *FALLBACK_MODELS):
        if name and name not in seen:
            seen.add(name)
            ordered.append(name)
    return ordered


def configure(api_key: str) -> None:
    genai.configure(api_key=api_key)


def _send(model_name: str, system: str, genai_hist: list[dict], prompt: str) -> str:
    model = genai.GenerativeModel(model_name, system_instruction=system)
    chat = model.start_chat(history=genai_hist)
    resp = chat.send_message(prompt)
    return (resp.text or "").strip()


def _quota_message(err: google_exceptions.ResourceExhausted) -> str:
    retry_s = 0
    m = re.search(r"retry in ([\d.]+)s", str(err), re.I)
    if m:
        retry_s = max(1, int(float(m.group(1))))
    wait = f" Wait ~{retry_s}s and try again." if retry_s else ""
    return (
        "Gemini API quota exceeded for this model/key."
        f"{wait} Set `GEMINI_MODEL=gemini-2.0-flash-lite` in `.env`, "
        "enable billing at https://ai.google.dev, or use a new API key."
    )


def mentor_reply(
    *,
    mode_instruction: str,
    user_message: str,
    problem_block: str,
    api_key: str,
    history: list[tuple[str, str]] | None = None,
    user_code: str | None = None,
    language: str = "Python",
) -> str:
    configure(api_key)
    system = f"{_BASE}\n\n{mode_instruction}"
    genai_hist: list[dict] = []
    for user_msg, model_msg in history or []:
        genai_hist.append({"role": "user", "parts": [user_msg]})
        genai_hist.append({"role": "model", "parts": [model_msg]})
    code_section = ""
    if user_code and user_code.strip():
        code_section = f"\n\nUser's current code ({language}):\n```\n{user_code.strip()}\n```"
    prompt = (
        f"Problem context:\n{problem_block}\n"
        f"{code_section}\n\n"
        f"Student message:\n{user_message}"
    )

    last_quota: google_exceptions.ResourceExhausted | None = None
    errors: list[str] = []
    for model_name in models_to_try():
        try:
            return _send(model_name, system, genai_hist, prompt)
        except google_exceptions.ResourceExhausted as e:
            last_quota = e
            errors.append(f"{model_name}: quota exceeded")
            continue
        except google_exceptions.NotFound:
            errors.append(f"{model_name}: not available")
            continue
        except google_exceptions.GoogleAPIError as e:
            errors.append(f"{model_name}: {e}")
            continue

    if last_quota:
        raise MentorAPIError(_quota_message(last_quota))
    detail = "; ".join(errors) if errors else "no models tried"
    raise MentorAPIError(f"Could not get a response from Gemini ({detail}).")
