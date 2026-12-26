from copy import deepcopy
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

from test_plugin import fixture

try:
    from PIL import Image
except ImportError:
    Image = None


ROOT = Path(os.environ.get("LECTURE_VISUAL_TEST_ROOT", Path(__file__).resolve().parents[1]))
CHECKER = ROOT / "skills/secondary-school-lecture-slide/scripts/visual_alignment.py"
@unittest.skipIf(Image is None, "Pillow is required for visual alignment tests")
class VisualAlignmentTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(CHECKER.is_file(), "visual alignment checker is missing from candidate")
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.deck = self.work / "lesson.pptx"
        fixture(self.deck, text="Mọi người đứng xa. Có dây điện rơi!")
        with BytesIO() as stream:
            Image.new("RGB", (4, 4), (20, 40, 60)).save(stream, "PNG")
            self.sample_png = stream.getvalue()
        (self.work / "slide-1.png").write_bytes(self.sample_png)
        self.review = {
            "schema_version": 1,
            "deck_sha256": self.sha(self.deck.read_bytes()),
            "slides": [{
                "number": 1,
                "anchor": "Tập nói lời cảnh báo",
                "render": {"path": "slide-1.png", "sha256": self.sha(self.sample_png)},
                "required": [{"cue": "Dây rơi trên đường", "result": "VISIBLE",
                              "observation": "Đầu dây nằm trên mặt đường phía bên phải"}],
                "excluded": [{"cue": "Học sinh bước vào vùng nguy hiểm", "result": "ABSENT",
                              "observation": "Hai học sinh đứng phía trong cổng"}],
            }],
        }

    @staticmethod
    def sha(value):
        return hashlib.sha256(value).hexdigest()

    def run_check(self, data=None, numbers=("1",), python_options=()):
        path = self.work / "review.json"
        path.write_text(json.dumps(self.review if data is None else data), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-B", *python_options, str(CHECKER), str(path), "--deck", str(self.deck), "--slides", *numbers],
            check=False, capture_output=True, encoding="utf-8", timeout=15,
            env=os.environ | {"PYTHONIOENCODING": "utf-8"},
        )
        self.assertIn(result.returncode, (0, 2), result.stderr)
        return result.returncode, json.loads(result.stdout)

    def test_complete_report_is_structural_only(self):
        code, result = self.run_check()
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "STRUCTURALLY_COMPLETE")
        self.assertEqual(result["checked_slides"], [1])

    def test_image_missing_the_object_named_in_dialogue_requires_revision(self):
        cue = self.review["slides"][0]["required"][0]
        cue.update(result="MISSING", observation="Ảnh chỉ có học sinh đứng tập hô trong lớp")
        code, result = self.run_check()
        self.assertEqual((code, result["status"]), (2, "REVISE"))
        self.assertIn("Dây rơi trên đường", result["revise"][0])

    def test_revealed_answer_and_misleading_safety_action_require_revision(self):
        self.review["slides"][0]["excluded"] = [
            {"cue": "Đáp án hiện trước câu hỏi", "result": "PRESENT", "observation": "Hình đã cho thấy đáp án"},
            {"cue": "Học sinh tiếp cận khi chưa an toàn", "result": "PRESENT", "observation": "Nhân vật bước tới dây"},
        ]
        code, result = self.run_check()
        self.assertEqual((code, result["status"]), (2, "REVISE"))
        self.assertEqual(len(result["revise"]), 2)

    def test_missing_scope_and_uncertain_cue_hold(self):
        baseline = deepcopy(self.review)
        self.review["slides"] = []
        self.assertEqual(self.run_check()[1]["status"], "HOLD")
        baseline["slides"][0]["required"][0]["result"] = "UNCERTAIN"
        self.assertEqual(self.run_check(baseline)[1]["status"], "HOLD")
        self.assertEqual(self.run_check(baseline, ("2",))[1]["status"], "HOLD")

    def test_missing_concrete_observation_holds(self):
        self.review["slides"][0]["required"][0]["observation"] = ""
        self.assertEqual(self.run_check()[1]["status"], "HOLD")

    def test_hash_binding_rejects_stale_image_and_deck(self):
        (self.work / "slide-1.png").write_bytes(self.sample_png + b"changed")
        self.assertEqual(self.run_check()[1]["status"], "HOLD")
        (self.work / "slide-1.png").write_bytes(self.sample_png)
        fixture(self.deck, text="A different PowerPoint")
        self.assertEqual(self.run_check()[1]["status"], "HOLD")

    def test_non_image_bytes_with_matching_sha_are_not_render_evidence(self):
        invalid = b"Not an image, even if its SHA-256 matches."
        (self.work / "slide-1.png").write_bytes(invalid)
        self.review["slides"][0]["render"]["sha256"] = self.sha(invalid)
        self.assertEqual(self.run_check()[1]["status"], "HOLD")

    def test_png_headers_without_pixel_data_hold(self):
        no_pixels = self.sample_png[:33] + self.sample_png[-12:]
        (self.work / "slide-1.png").write_bytes(no_pixels)
        self.review["slides"][0]["render"]["sha256"] = self.sha(no_pixels)
        self.assertEqual(self.run_check()[1]["status"], "HOLD")

    def test_missing_pillow_returns_hold_with_requirement(self):
        code, result = self.run_check(python_options=("-E", "-S"))
        self.assertEqual((code, result["status"]), (2, "HOLD"))
        self.assertIn("Pillow is required", result["hold"][0])

    def test_two_copies_of_the_same_image_need_an_explanation(self):
        with ZipFile(self.deck) as package:
            parts = {name: package.read(name) for name in package.namelist()}
        main = "ppt/presentation.xml"
        relationships = "ppt/_rels/presentation.xml.rels"
        parts[main] = parts[main].replace(b"</p:sldIdLst>",
            b'<p:sldId r:id="rId2"/></p:sldIdLst>')
        parts[relationships] = parts[relationships].replace(b"</Relationships>",
            b'<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide2.xml"/></Relationships>')
        parts["ppt/slides/slide2.xml"] = parts["ppt/slides/slide1.xml"]
        with ZipFile(self.deck, "w") as package:
            for name, contents in parts.items():
                package.writestr(name, contents)
        self.review["deck_sha256"] = self.sha(self.deck.read_bytes())
        (self.work / "slide-2.png").write_bytes(self.sample_png)
        second = deepcopy(self.review["slides"][0])
        second["number"] = 2
        second["render"]["path"] = "slide-2.png"
        self.review["slides"].append(second)
        code, result = self.run_check(numbers=("1", "2"))
        self.assertEqual((code, result["status"]), (2, "HOLD"))
        self.assertIn("identical render", result["hold"][0])
        second["identical_render"] = {"slide": 1, "reason": "The two slides intentionally repeat the same practice prompt."}
        self.assertEqual(self.run_check(numbers=("1", "2"))[1]["status"], "STRUCTURALLY_COMPLETE")

    def test_external_path_is_out_of_review_scope(self):
        self.review["slides"][0]["render"]["path"] = str(self.work / "slide-1.png")
        self.assertEqual(self.run_check()[1]["status"], "HOLD")


if __name__ == "__main__":
    unittest.main()
