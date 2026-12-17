import unittest
from unittest.mock import Mock
from workflow import review


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.notes = [dict(file="a.md", sha256="example", sections={
            "Method": [{"line": 7, "text": "Review notes."}], "Limitations": []})]

    def test_retry(self):
        result = review(self.notes, Mock(side_effect=[88, 7]))
        self.assertEqual(result["calls"], 2)
        self.assertEqual(result["rows"][0]["text"], "Review notes.")
        self.assertEqual(result["rows"][1]["status"], "missing")

    def test_hard_stop(self):
        result = review(self.notes, Mock(return_value=True))
        self.assertEqual(result["rows"][0]["status"], "invalid_selection")
        self.assertEqual(result["calls"], 2)

    def test_budget(self):
        self.assertEqual(review(self.notes, Mock(), 0)["calls"], 0)

    def test_abstain(self):
        self.assertEqual(review(self.notes, Mock(return_value=0))["rows"][0]["status"], "abstained")
