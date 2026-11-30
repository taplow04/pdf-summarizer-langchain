import unittest

from pdf_processor import PDFProcessor


class TestPDFProcessor(unittest.TestCase):
    def setUp(self) -> None:
        self.processor = PDFProcessor()

    def test_clean_text_normalizes_whitespace_and_control_chars(self) -> None:
        raw = "Hello\x00  world\n\n\nAgain"
        self.assertEqual(self.processor.clean_text(raw), "Hello world\n\nAgain")

    def test_count_tokens_is_positive_for_text(self) -> None:
        self.assertGreater(self.processor.count_tokens("Solar power is clean energy."), 0)

    def test_chunk_text_respects_token_limit(self) -> None:
        text = (
            "Solar power is renewable. Wind power is renewable too. "
            "Hydropower uses moving water. Batteries store electricity."
        )
        chunks = self.processor.chunk_text(text, max_tokens=12)
        self.assertTrue(chunks)
        for chunk in chunks:
            self.assertLessEqual(self.processor.count_tokens(chunk), 12)
        self.assertIn("Solar", chunks[0])

    def test_chunk_text_rejects_empty_input(self) -> None:
        with self.assertRaises(ValueError):
            self.processor.chunk_text("   ")

    def test_chunk_text_rejects_invalid_limit(self) -> None:
        with self.assertRaises(ValueError):
            self.processor.chunk_text("Some text.", max_tokens=0)


if __name__ == "__main__":
    unittest.main()
