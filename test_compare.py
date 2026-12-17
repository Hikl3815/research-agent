from unittest.mock import Mock
import unittest
from pathlib import Path
from compare import compare, extract, render


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.folder = Mock()
        self.path = Mock()
        self.path.name = "a b.md"
        self.path.read_bytes.return_value = "## 方法\n分词 | 检索\n### 附录\n忽略\n".encode()
        self.path.is_symlink.return_value = False
        self.folder.glob.return_value = [self.path]

    def test_line_and_boundary(self):
        self.assertEqual(extract(self.path, ["方法"])["sections"]["方法"],
                         [{"line": 2, "text": "分词 | 检索"}])

    def test_missing_and_links(self):
        md = render([extract(self.path, ["方法", "Missing"])], Path("notes"))
        self.assertIn("Not recorded", md)
        self.assertIn("notes/a%20b.md?plain=1#L2", md)
        self.assertIn(r"分词 \| 检索", md)

    def test_duplicate_topic(self):
        with self.assertRaises(ValueError):
            compare(self.folder, ["Method", " method "])

    def test_ignore_code(self):
        self.path.read_bytes.return_value = b"~~~py\n## Method\nwrong\n~~~\n## METHOD\nright"
        self.assertEqual(extract(self.path, ["Method"])["sections"]["Method"][0]["text"], "right")

    def test_version_changes(self):
        before = extract(self.path, [])["sha256"]
        self.path.read_bytes.return_value = b"new"
        self.assertNotEqual(before, extract(self.path, [])["sha256"])

    def test_example_matches(self):
        actual = render(compare(Path("examples"), ["Method", "Evaluation", "Limitations"]), Path("examples"))
        self.assertEqual(actual, Path("comparison.md").read_text(encoding="utf-8").strip())
