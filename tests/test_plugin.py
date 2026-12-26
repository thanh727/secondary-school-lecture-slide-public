import importlib.util
import json
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "secondary-school-lecture-slide"
spec = importlib.util.spec_from_file_location("inventory", SKILL / "scripts/pptx_inventory.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def fixture(path, text="A", timing=True, missing=False):
    ns = f'xmlns:p="{mod.P}" xmlns:a="{mod.A}" xmlns:r="{mod.R}"'
    relationship = f'<Relationships xmlns="{mod.PKG}"><Relationship Id="rId1" Type="{mod.R}/slide" Target="slides/slide1.xml"/></Relationships>'
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("ppt/presentation.xml", f'<p:presentation {ns}><p:sldIdLst><p:sldId r:id="rId1"/></p:sldIdLst></p:presentation>')
        z.writestr("ppt/_rels/presentation.xml.rels", relationship)
        if not missing:
            tim = "<p:timing/>" if timing else ""
            z.writestr("ppt/slides/slide1.xml", f'<p:sld {ns}><a:t>{text}</a:t>{tim}</p:sld>')

class TestPlugin(unittest.TestCase):
    def test_manifest_and_references(self):
        manifest = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(manifest["name"], SKILL.name)
        self.assertEqual(manifest["skills"], "./skills/")
        skill = (SKILL / "SKILL.md").read_text()
        self.assertTrue(skill.startswith("---\nname: secondary-school-lecture-slide\n"))
        for link in re.findall(r'\]\((references/[^)]+)\)', skill):
            self.assertTrue((SKILL / link).is_file(), link)
        self.assertTrue((SKILL / "scripts/pptx_inventory.py").is_file())

    def test_detect_text_and_timing_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.pptx", Path(tmp) / "b.pptx"
            fixture(a)
            fixture(b, text="B", timing=False)
            old, new = mod.inventory(a), mod.inventory(b)
            self.assertEqual(old["declared_slides"], 1)
            self.assertEqual(old["slides"][0]["text"], ["A"])
            differences = mod.compare(old, new)["differences"]
            self.assertEqual(differences[0]["fields"], ["text", "timing_sha256"])

    def test_missing_slide_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.pptx"
            fixture(p, missing=True)
            result = mod.inventory(p)
            self.assertEqual(result["declared_slides"], 1)
            self.assertEqual(len(result["missing_targets"]), 1)

if __name__ == "__main__":
    unittest.main()
