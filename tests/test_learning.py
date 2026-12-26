import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/lesson-learning-curator/scripts/learning_ledger.py"
spec = importlib.util.spec_from_file_location("lesson_learning", SCRIPT)
ledger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger)

def add(path, **changes):
    args = dict(case="test-lesson-1", category="layout", scope="global", selector="",
                before="Labels overlapped", change="Moved labels", evidence="Rendered comparison",
                proposal="Place labels next to each target and check overlap")
    args.update(changes)
    return ledger.record(path, **args)

class TestLearning(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "private" / "ledger.jsonl"

    def tearDown(self):
        self.temp.cleanup()

    def test_observed_is_not_a_rule_and_duplicate_is_idempotent(self):
        first = add(self.path)
        second = add(self.path)
        self.assertFalse(first["duplicate"])
        self.assertTrue(second["duplicate"])
        self.assertEqual(first["id"], second["id"])
        self.assertEqual(len(self.path.read_text().splitlines()), 1)
        self.assertEqual(ledger.rules(self.path), [])

    def test_verify_promote_retire_sequence(self):
        ident = add(self.path)["id"]
        with self.assertRaises(ValueError):
            ledger.transition(self.path, ident, "PROMOTED", "Owner approved")
        ledger.transition(self.path, ident, "VERIFIED", "Independent rendering review")
        self.assertEqual(ledger.rules(self.path), [])
        ledger.transition(self.path, ident, "PROMOTED", "Explicit owner approval for global scope")
        self.assertEqual(ledger.rules(self.path)[0]["id"], ident)
        ledger.transition(self.path, ident, "RETIRED", "Owner withdrew approval")
        self.assertEqual(ledger.rules(self.path), [])
        self.assertEqual(len(ledger.read_items(self.path)[0]["history"]), 4)

    def test_reject_is_terminal(self):
        ident = add(self.path)["id"]
        ledger.transition(self.path, ident, "REJECTED", "Original issue not reproduced")
        with self.assertRaises(ValueError):
            ledger.transition(self.path, ident, "VERIFIED", "Recheck")
        self.assertEqual(ledger.rules(self.path), [])

    def test_profile_subject_isolation(self):
        with self.assertRaises(ValueError):
            add(self.path, category="teacher-preference", scope="global")
        with self.assertRaises(ValueError):
            add(self.path, scope="subject")
        first = add(self.path, scope="profile", selector="teacher-A", category="teacher-preference")["id"]
        second = add(self.path, scope="subject", selector="Technology", category="curriculum")["id"]
        for ident in (first, second):
            ledger.transition(self.path, ident, "VERIFIED", "Independent evidence")
            ledger.transition(self.path, ident, "PROMOTED", "Owner confirmed exact scope")
        self.assertEqual(ledger.rules(self.path), [])
        self.assertEqual([r["id"] for r in ledger.rules(self.path, profile="teacher-a")], [first])
        self.assertEqual([r["id"] for r in ledger.rules(self.path, subject="technology")], [second])
        self.assertEqual(ledger.rules(self.path, profile="teacher-b", subject="biology"), [])

    def test_corrupted_transition_fails_closed(self):
        self.path.parent.mkdir()
        self.path.write_text(json.dumps({"id":"unknown","state":"PROMOTED"})+"\n")
        with self.assertRaises(ValueError):
            ledger.rules(self.path)

    def test_all_roles_packaged(self):
        expected = {"secondary-school-lecture-slide","lesson-idea-director","lesson-visual-director",
                    "lesson-independent-review","lesson-learning-curator","lesson-curriculum-expert","lesson-subject-expert","lesson-graphic-illustrator","lesson-technical-graphics","lesson-asset-librarian","lesson-video-producer","lesson-animation-director"}
        self.assertEqual({p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}, expected)
        manifest = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(manifest["version"], "0.6.4")

if __name__ == "__main__":
    unittest.main()
