import unittest

from logpulse.analyzer import analyze_lines, normalize_error, parse_line


class AnalyzerTests(unittest.TestCase):
    def test_parse_line_valid_and_invalid(self):
        ok = parse_line("2026-02-10T00:00:01Z INFO startup complete")
        self.assertIsNotNone(ok)
        self.assertEqual(ok.level, "INFO")
        self.assertIsNone(parse_line("nonsense line"))

    def test_normalize_error_masks_numbers(self):
        raw = "db timeout after 42 seconds for user 1234"
        self.assertEqual(normalize_error(raw), "db timeout after {n} seconds for user {n}")

    def test_analysis_counts_patterns_and_bursts(self):
        lines = [
            "2026-02-10T00:00:00Z INFO app started",
            "2026-02-10T00:00:01Z ERROR failed order 123",
            "2026-02-10T00:00:02Z ERROR failed order 456",
            "2026-02-10T00:00:03Z CRITICAL failed order 789",
            "2026-02-10T00:00:04Z ERROR failed order 888",
            "2026-02-10T00:00:05Z ERROR failed order 999",
            "garbled",
        ]
        report = analyze_lines(lines, burst_threshold=4, burst_window_seconds=60)
        self.assertEqual(report["counts"]["INFO"], 1)
        self.assertEqual(report["counts"]["ERROR"], 4)
        self.assertEqual(report["counts"]["CRITICAL"], 1)
        self.assertEqual(report["invalid_lines"], 1)
        self.assertEqual(report["top_error_patterns"][0]["pattern"], "failed order {n}")
        self.assertEqual(report["top_error_patterns"][0]["count"], 5)
        self.assertEqual(len(report["burst_windows"]), 1)


if __name__ == "__main__":
    unittest.main()
