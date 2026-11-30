"""Run a live end-to-end smoke test using the configured Gemini key."""

import tempfile
from pathlib import Path

from dotenv import load_dotenv

from pdf_processor import PDFProcessor
from summarizer import PDFSummarizer
from tests.create_sample_pdf import create_sample_pdf


def main() -> None:
    load_dotenv()

    with tempfile.TemporaryDirectory() as temp_dir:
        pdf_path = create_sample_pdf(Path(temp_dir) / "sample.pdf")

        with pdf_path.open("rb") as handle:
            processor = PDFProcessor()
            raw_text = processor.extract_text_from_pdf(handle)

        clean_text = processor.clean_text(raw_text)
        chunks = processor.chunk_text(clean_text, max_tokens=2000)
        print(f"Extracted {len(raw_text)} chars into {len(chunks)} chunk(s)")

        summarizer = PDFSummarizer()
        result = summarizer.summarize_chunks(chunks, "brief")
        print(f"Model: {result['model']}")
        print(f"Final summary:\n{result['combined_summary']}")

        analysis = summarizer.analyze_document_structure(clean_text)
        print(f"Analysis status: {analysis['status']}")

        quotes = summarizer.extract_key_quotes(clean_text[:5000])
        print(f"Quotes extracted: {len(quotes)}")
        for index, quote in enumerate(quotes, start=1):
            print(f"  {index}. {quote}")


if __name__ == "__main__":
    main()
