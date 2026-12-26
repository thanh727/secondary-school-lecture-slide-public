import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/lesson-animation-director/scripts"))
try:
    import animation_show as anim
    from pptx import Presentation
    from pptx.util import Inches
except ImportError:
    anim=None

@unittest.skipUnless(anim is not None,"lxml/python-pptx unavailable")
class TestAnimation(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.deck=self.root/"fixture.pptx"
        ppt=Presentation()
        slide=ppt.slides.add_slide(ppt.slide_layouts[6])
        self.id1=slide.shapes.add_textbox(Inches(1),Inches(1),Inches(3),Inches(1)).shape_id
        slide.shapes[-1].text="Show question first"
        self.id2=slide.shapes.add_textbox(Inches(1),Inches(2),Inches(3),Inches(1)).shape_id
        slide.shapes[-1].text="Show answer later"
        slide2=ppt.slides.add_slide(ppt.slide_layouts[6])
        slide2.shapes.add_textbox(Inches(1),Inches(1),Inches(3),Inches(1)).text="Static"
        ppt.save(self.deck)
        self.plan={"deck_sha256":anim.sha(self.deck),"slides":[
            {"slide":1,"mode":"animate","purpose":"Synthetic staged reveal","effects":[
              {"shape_id":self.id1,"effect":"appear","trigger":"click","purpose":"Question"},
              {"shape_id":self.id2,"effect":"appear","trigger":"click","purpose":"Answer"}]},
            {"slide":2,"mode":"static","purpose":"Reading","reason":"Full text needed"}]}
    def tearDown(self):self.temp.cleanup()
    def test_real_pptx_native_effects_and_preservation(self):
        out=self.root/"animated.pptx"
        result=anim.compile_native(self.deck,self.plan,out)
        self.assertEqual(result["status"],"STRUCTURAL_PASS_PLAYBACK_PENDING")
        self.assertEqual(anim.sha(self.deck),self.plan["deck_sha256"])
        info=anim.inspect(out)
        self.assertEqual([r["target_shape_ids"] for r in info["slides"][0]["native_effect_nodes"]],[[self.id1],[self.id2]])
        self.assertFalse(info["slides"][1]["has_timing"])
        x=Presentation(out)
        self.assertEqual(x.slides[0].shapes[1].text,"Show answer later")
        with zipfile.ZipFile(self.deck) as a,zipfile.ZipFile(out) as b:
            self.assertEqual([n for n in a.namelist() if a.read(n)!=b.read(n)],["ppt/slides/slide1.xml"])
        with self.assertRaises(ValueError):anim.compile_native(self.deck,self.plan,out)
        self.plan["deck_sha256"]=anim.sha(out)
        with self.assertRaises(ValueError):anim.compile_native(out,self.plan,self.root/"unsafe.pptx")
    def test_vba_advanced_and_safe_preflight(self):
        self.plan["slides"][0]["effects"][1].update(effect="fade",trigger="with_previous",duration_ms=450)
        with self.assertRaises(ValueError):anim.validate(self.deck,self.plan,"native")
        out=self.root/"effects.bas"
        r=anim.generate_vba(self.deck,self.plan,out)
        self.assertEqual(r["status"],"VBA_GENERATED_NOT_EXECUTED")
        code=out.read_text()
        self.assertIn("msoAnimEffectFade",code);self.assertIn("msoAnimTriggerWithPrevious",code)
        self.assertIn("Existing animation",code);self.assertIn("Rename and open a working copy",code)
        self.assertIn("e.Timing.Duration = 0.450",code)
        self.assertNotIn(".SaveAs",code);self.assertNotIn("Shell(",code)
    def test_invalid_targets_and_incomplete_scope(self):
        self.plan["slides"][0]["effects"][0]["shape_id"]=99999
        with self.assertRaises(ValueError):anim.validate(self.deck,self.plan,"vba")
        self.plan["slides"][0]["effects"][0]["shape_id"]=self.id1
        self.plan["slides"].pop()
        with self.assertRaises(ValueError):anim.validate(self.deck,self.plan,"vba")
    def test_wrong_hash_first_trigger_duplicate_entrance(self):
        original=self.plan["deck_sha256"];self.plan["deck_sha256"]="0"*64
        with self.assertRaises(ValueError):anim.validate(self.deck,self.plan,"native")
        self.plan["deck_sha256"]=original
        effects=self.plan["slides"][0]["effects"];effects[0]["trigger"]="after_previous"
        with self.assertRaises(ValueError):anim.validate(self.deck,self.plan,"vba")
        effects[0]["trigger"]="click";effects[1]["shape_id"]=self.id1
        with self.assertRaises(ValueError):anim.validate(self.deck,self.plan,"native")
if __name__=="__main__":unittest.main()
