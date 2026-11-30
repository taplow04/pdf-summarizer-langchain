import unittest

from utils import create_summary_dataframe, estimate_processing_time, export_summary_to_text


SAMPLE = {
    "summary_type": "bullet_points",
    "total_chunks": 2,
    "combined_summary": "- Solar is renewable.\n- Wind is renewable.",
    "individual_summaries": [
        {
            "chunk_number": 1,
            "summary": "- Solar is renewable.",
            "ok": True,
            "original_length": 100,
            "summary_length": 21,
        },
        {
            "chunk_number": 2,
            "summary": "Error processing chunk: timeout",
            "ok": False,
            "original_length": 80,
            "summary_length": 0,
        },
    ],
}


class TestUtils(unittest.TestCase):
    def test_export_contains_header_and_final_summary(self) -> None:
        report = export_summary_to_text(SAMPLE, "energy.pdf")
        self.assertIn("File: energy.pdf", report)
        self.assertIn("FINAL SUMMARY", report)
        self.assertIn("Chunk 2 (FAILED)", report)

    def test_dataframe_has_one_row_per_chunk(self) -> None:
        frame = create_summary_dataframe(SAMPLE)
        self.assertEqual(len(frame), 2)
        self.assertEqual(list(frame["Status"]), ["Success", "Error"])

    def test_processing_estimate_returns_readable_text(self) -> None:
        self.assertTrue(estimate_processing_time(4).startswith("~"))


if __name__ == "__main__":
    unittest.main()
