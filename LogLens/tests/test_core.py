import unittest

from loglens.core import analyze_lines, classify_level


class ClassifyLevelTests(unittest.TestCase):
    def test_normalizes_common_aliases(self):
        self.assertEqual(classify_level("[warn] disk nearly full"), "WARNING")
        self.assertEqual(classify_level("FATAL: process stopped"), "CRITICAL")

    def test_unknown_level(self):
        self.assertEqual(classify_level("application started"), "UNKNOWN")


class AnalyzeLinesTests(unittest.TestCase):
    def setUp(self):
        self.lines = [
            "INFO service started\n",
            "ERROR connection refused\n",
            "WARN disk nearly full\n",
            "debug retry scheduled\n",
        ]

    def test_counts_and_line_numbers(self):
        result = analyze_lines(self.lines, level="ERROR")
        self.assertEqual(result["total_lines"], 4)
        self.assertEqual(result["matched_lines"], 1)
        self.assertEqual(result["matches"][0]["line"], 2)

    def test_literal_search_is_case_insensitive_when_requested(self):
        result = analyze_lines(self.lines, contains="SERVICE", ignore_case=True)
        self.assertEqual(result["matched_lines"], 1)

    def test_regex_filter(self):
        result = analyze_lines(self.lines, regex=r"refused|scheduled")
        self.assertEqual(result["matched_lines"], 2)

    def test_filters_are_combined(self):
        result = analyze_lines(self.lines, level="WARNING", contains="disk")
        self.assertEqual(result["matched_lines"], 1)


if __name__ == "__main__":
    unittest.main()
