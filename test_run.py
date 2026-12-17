import unittest
from run import summary


class Scores(unittest.TestCase):
    def row(self, target, status, source="a"):
        return dict(target=target, status=status, sources=["a"], claims=[{"source":source}])

    def test_wrong_source(self):
        report = summary([self.row("b", "quotes_located")])
        self.assertEqual(report["answers_citing_target"], 0)

    def test_bad_json_is_not_abstention(self):
        report = summary([self.row(None, "invalid_json")])
        self.assertEqual(report["explicit_or_no_match_abstentions"], 0)

    def test_negative_with_quote(self):
        report = summary([self.row(None, "quotes_located")])
        self.assertEqual(report["unanswerable_emitted"], 1)

    def test_valid(self):
        report = summary([self.row("a", "quotes_located")])
        self.assertEqual(report["answers_citing_target"], 1)
