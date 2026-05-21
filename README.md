# LeetCode AI Mentor

Streamlit app that mentors you through LeetCode-style problems using Google Gemini. It teaches problem-solving (hints, approach, complexity) instead of dumping full solutions.

## Features

- **Mentor modes:** Understand, Hint, Approach, Complexity, Review, Debug
- Paste problem title, description, examples, and constraints
- Optional code paste for Review / Debug (Python, Java, C++, JavaScript, Go, Rust)
- Chat history for follow-up questions
- Automatic model fallback on quota or unavailable models

## Setup

1. Clone the repo:

```bash
git clone https://github.com/varshith9032/leetcode-ai-mentor.git
cd leetcode-ai-mentor
```

2. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and add your [Google AI Studio](https://aistudio.google.com/apikey) key:

```env
GOOGLE_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-flash
```

4. Run the app:

```bash
streamlit run app.py
```

Open **http://localhost:8501**

## Deploy on Streamlit Cloud

1. Push this repo to GitHub (do **not** commit `.env`).
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app** → select this repo.
3. Main file: `app.py`
4. Under **Secrets**, add:

```toml
GOOGLE_API_KEY = "your_key_here"
GEMINI_MODEL = "gemini-2.5-flash"
```

## Project structure

| File | Purpose |
|------|---------|
| `app.py` | Streamlit UI |
| `llm.py` | Gemini API calls and model fallback |
| `mentor.py` | Mentor modes and problem formatting |
| `requirements.txt` | Python dependencies |

## Notes

- Keep `.env` local only — never commit API keys to a public repo.
- If you hit quota errors, wait and retry, switch `GEMINI_MODEL`, or use a new API key.

## License

MIT
