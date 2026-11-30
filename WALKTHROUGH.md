# Walkthrough

This document explains how the app turns an uploaded PDF into a final Gemini-generated summary.

## 1. Startup and configuration

`app.py` loads `.env` with `python-dotenv`, validates that `GEMINI_API_KEY` exists, and sets up the Streamlit page. The sidebar lets you choose:

- Gemini model
- summary style
- maximum tokens per chunk
- whether to show document analysis
- whether to extract key quotes

The `PDFProcessor` and `PDFSummarizer` are created once and reused in `st.session_state`. A new `PDFSummarizer` is created when the selected model changes.

## 2. PDF upload

When a PDF is uploaded, `PDFProcessor.get_pdf_metadata()` reads page count and optional metadata using `pypdf`. Results are cleared automatically when the uploaded file changes or is removed.

## 3. Text extraction

`PDFProcessor.extract_text_from_pdf()` reads each page and calls `page.extract_text()`. Pages that fail are skipped and logged rather than failing the whole document. If extraction produces no text, the app shows a clear scanned-PDF/OCR message.

## 4. Text cleaning

`PDFProcessor.clean_text()` removes control characters, collapses repeated spaces, normalizes line spacing, and trims the result. This reduces noise before tokenization.

## 5. Token counting and chunking

`PDFProcessor.count_tokens()` uses `tiktoken`'s `cl100k_base` encoding as an approximation for Gemini token counts.

`PDFProcessor.chunk_text()`:

1. Splits text on sentence boundaries.
2. Counts tokens in each sentence.
3. Hard-splits any sentence larger than the chunk limit.
4. Packs pieces into chunks without exceeding the requested token budget.

The default is 8,000 tokens per chunk.

## 6. Summarization (map phase)

`PDFSummarizer.summarize_chunks()` builds one prompt input per chunk. Each uses the `CHUNK_SUMMARY` `ChatPromptTemplate` plus the selected style instructions from `prompts.py`.

Chunks are processed concurrently with `max_concurrency=4`. Failures are captured per chunk instead of aborting the entire run.

## 7. Combining (reduce phase)

Successful chunk summaries are numbered and passed to the `COMBINE` prompt. The model merges them into one cohesive final summary, removes repetition, and preserves important facts.

If combining fails, the app falls back to displaying the numbered chunk summaries so the user still gets partial output.

## 8. Optional analysis and quotes

- `ANALYSIS` asks Gemini for document type, themes, sections, audience, and purpose.
- `QUOTES` asks for verbatim key quotes, one per line. The response is cleaned and limited to ten quotes.

Both are optional because they add latency and token usage.

## 9. Display and export

`utils.py` renders metrics, the final summary, and expandable per-chunk summaries. It also builds:

- a plain-text report via `export_summary_to_text()`
- a pandas DataFrame via `create_summary_dataframe()` for CSV export and statistics

All results are stored in `st.session_state`, so clicking a download button does not rerun the pipeline.
