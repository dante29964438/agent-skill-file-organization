import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plan_organization import build_plan, category_for, clean_name  # noqa: E402


class TestHelpers(unittest.TestCase):
    def test_category(self):
        self.assertEqual(category_for(Path("a.PDF")), "documents")
        self.assertEqual(category_for(Path("a.mp4")), "video")
        self.assertEqual(category_for(Path("a.xyz")), "other")

    def test_clean_name(self):
        self.assertEqual(clean_name(Path("My Report (Final).PDF")), "my-report-final.pdf")
        self.assertEqual(clean_name(Path("!!!.txt")), "unnamed.txt")


class TestPlan(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, data=b"x"):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        return p

    def test_plan_classifies_and_never_moves(self):
        self.write("Invoice 2026.pdf")
        self.write("photo.JPG")
        plan = build_plan(self.root)
        dests = {a["source"]: a["destination"] for a in plan["actions"]}
        self.assertEqual(dests["Invoice 2026.pdf"], "documents/invoice-2026.pdf")
        self.assertEqual(dests["photo.JPG"], "images/photo.jpg")
        self.assertTrue((self.root / "Invoice 2026.pdf").exists())

    def test_collision_gets_suffix(self):
        self.write("a b.txt")
        self.write("a-b.txt")
        plan = build_plan(self.root)
        dests = sorted(a["destination"] for a in plan["actions"])
        self.assertEqual(dests, ["documents/a-b-2.txt", "documents/a-b.txt"])

    def test_duplicates_flagged_not_deleted(self):
        self.write("one.txt", b"same")
        self.write("two.txt", b"same")
        self.write("three.txt", b"different")
        plan = build_plan(self.root, hash_duplicates=True)
        self.assertEqual(plan["summary"]["duplicates"], 1)
        dup = [a for a in plan["actions"] if "duplicate_of" in a]
        self.assertEqual(len(dup), 1)
        self.assertTrue((self.root / dup[0]["source"]).exists())

    def test_hidden_and_recursive_defaults(self):
        self.write(".secret.txt")
        self.write("sub/nested.txt")
        self.assertEqual(build_plan(self.root)["summary"]["total_files"], 0)
        plan = build_plan(self.root, recursive=True, include_hidden=True)
        self.assertEqual(plan["summary"]["total_files"], 2)

    def test_missing_directory_raises(self):
        with self.assertRaises(NotADirectoryError):
            build_plan(self.root / "nope")


if __name__ == "__main__":
    unittest.main()
