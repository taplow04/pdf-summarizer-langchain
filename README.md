# 📄 PDF AI Summarizer

A Streamlit app that summarizes PDF documents with **Google Gemini** through **LangChain**. Upload a PDF, choose a summary style, and get a final summary, structural analysis, optional key quotes, and downloadable reports.

## Features

- Extracts and cleans text from PDFs with `pypdf`.
- Splits long documents into token-limited chunks.
- Uses a map/reduce pipeline: summarize each chunk, then combine into one final summary.
- Four summary styles:
  - `brief` — 2–3 sentence overview
  - `detailed` — themes, findings, details, and conclusions
  - `bullet_points` — scannable bullets
  - `executive` — business-focused insights and recommendations
- Optional document structure analysis.
- Optional verbatim key quote extraction.
- Export summary as `.txt` and per-chunk statistics as `.csv`.
- Clean `ChatPromptTemplate`s kept in `prompts.py`.

## Requirements

- Python 3.10+
- A Google Gemini API key from <https://aistudio.google.com/apikey>

## Setup

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your local environment file:

```bash
cp .env.example .env
```

Then edit `.env`:

```env
GEMINI_API_KEY=your_real_api_key_here
GEMINI_MODEL=gemini-3.1-flash-lite
```

> `.env` is gitignored. Never commit your API key.

## Run

```bash
streamlit run app.py
```

Open the local URL Streamlit prints (usually <http://localhost:8501>).

## Project structure

```text
app.py                         Streamlit UI and pipeline orchestration
pdf_processor.py               PDF extraction, cleaning, token counting, chunking
summarizer.py                  Gemini/LangChain chains and map/reduce logic
prompts.py                     All ChatPromptTemplates and style instructions
utils.py                       Display, export, statistics, API key helpers
tests/                         Unit tests and optional live smoke test
.env.example                   Environment variable template
requirements.txt               Runtime dependencies
WALKTHROUGH.md                 Detailed pipeline walkthrough
pdfsummarizer_architecture.html Visual architecture reference
```

## How it works

```text
PDF → extract text → clean text → chunk by tokens
                                      │
                  ┌───────────────────┼───────────────────┐
                  ▼                   ▼                   ▼
             summary 1           summary 2          ... summary N   (map)
                  └───────────────────┼───────────────────┘
                                      ▼
                            combine → final summary                  (reduce)
```

Optional branches analyze document structure and extract key quotes from the cleaned text.

## Tests

Run unit tests:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

Run the optional live smoke test (uses your real Gemini API key):

```bash
python -m tests.smoke_test
```

## Troubleshooting

- **“No extractable text”** — the PDF is likely scanned images. Run OCR first.
- **429 / rate limit** — wait and retry, use a smaller document, or lower concurrency.
- **Model not available / 404** — set `GEMINI_MODEL` to a model your key can access, or choose another model in the sidebar.
- **API key not found** — ensure `.env` is next to `app.py` and contains `GEMINI_API_KEY`.
