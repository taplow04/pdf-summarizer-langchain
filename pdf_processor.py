"""PDF text extraction, cleaning, token counting, and chunking."""

import logging
import re

import tiktoken
from pypdf import PdfReader

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Prepare PDF text for Gemini summarization."""

    def __init__(self) -> None:
        # cl100k_base is an approximation for Gemini token counts. It is used
        # only for chunk sizing, not for billing or exact limits.
        self.encoding = tiktoken.get_encoding("cl100k_base")

    def extract_text_from_pdf(self, pdf_file) -> str:
        """Return text from all pages; skip pages that fail to extract."""
        try:
            pdf_file.seek(0)
            reader = PdfReader(pdf_file)
            pages: list[str] = []

            for page_num, page in enumerate(reader.pages, start=1):
                try:
                    pages.append(page.extract_text() or "")
                except Exception as exc:  # noqa: BLE001 - one bad page should not fail all
                    logger.warning("Skipping page %d: %s", page_num, exc)

            return "\n\n".join(pages)
        except Exception as exc:
            raise RuntimeError(f"Error reading PDF: {exc}") from exc

    def clean_text(self, text: str) -> str:
        """Remove control characters and normalize whitespace."""
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r" ?\n ?", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def count_tokens(self, text: str) -> int:
        """Return the approximate token count for ``text``."""
        return len(self.encoding.encode(text, disallowed_special=()))

    def chunk_text(self, text: str, max_tokens: int = 8000) -> list[str]:
        """Split text into chunks of at most ``max_tokens``.

        Prefer sentence boundaries; fall back to hard token splits when a
        single sentence is larger than the requested chunk size.
        """
        if max_tokens < 1:
            raise ValueError("max_tokens must be at least 1")
        if not text or not text.strip():
            raise ValueError("No extractable text — the PDF may be scanned images")

        pieces: list[tuple[str, int]] = []

        for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
            if not sentence.strip():
                continue

            tokens = self.encoding.encode(sentence, disallowed_special=())
            if len(tokens) <= max_tokens:
                pieces.append((sentence, len(tokens)))
                continue

            for start in range(0, len(tokens), max_tokens):
                window = tokens[start : start + max_tokens]
                pieces.append((self.encoding.decode(window), len(window)))

        chunks: list[str] = []
        current: list[str] = []
        current_tokens = 0

        for piece, token_count in pieces:
            # +1 approximates the joining space between pieces.
            if current and current_tokens + token_count + 1 > max_tokens:
                chunks.append(" ".join(current))
                current, current_tokens = [], 0

            current.append(piece)
            current_tokens += token_count + 1

        if current:
            chunks.append(" ".join(current))

        return chunks

    def get_pdf_metadata(self, pdf_file) -> dict:
        """Return page count, title, author, and subject."""
        try:
            pdf_file.seek(0)
            reader = PdfReader(pdf_file)
            metadata = reader.metadata or {}

            def field(key: str) -> str:
                return metadata.get(key) or "Unknown"

            return {
                "num_pages": len(reader.pages),
                "title": field("/Title"),
                "author": field("/Author"),
                "subject": field("/Subject"),
            }
        except Exception as exc:  # noqa: BLE001 - metadata is best-effort
            return {"error": str(exc)}
