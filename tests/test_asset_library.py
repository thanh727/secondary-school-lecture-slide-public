import sys
from pathlib import Path
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/lesson-asset-librarian/scripts"))
import asset_library as assets

class TestAssets(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.lib=assets.Library(self.root/"store")
        self.svg=self.root/"fresh.svg"
        self.svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><circle r="4"/></svg>')
    def tearDown(self):
        self.lib.close();self.temp.cleanup()
    def add(self,**kwargs):
        d=dict(title="Observe",kind="icon",tags="quan sát activity",style="pastel",provenance="fixture original",rights="fixture rights",editable="SVG",actor="artist")
        d.update(kwargs)
        return self.lib.add(self.svg,**d)
    def approve(self,ident):
        return self.lib.transition(ident,"APPROVED","owner","fixture approval")
    def test_candidate_dedup_approval_reuse_retire(self):
        a=self.add();ident=a["id"]
        self.assertEqual(self.add()["id"],ident)
        self.assertEqual(self.lib.search(),[])
        self.assertEqual(len(self.lib.search("quan sát",include_candidates=True)),1)
        dest=self.root/"export.svg"
        with self.assertRaises(ValueError):self.lib.reuse(ident,dest,lesson="B07",actor="artist")
        self.approve(ident)
        self.lib.reuse(ident,dest,lesson="B07",actor="artist")
        self.assertEqual(dest.read_bytes(),self.svg.read_bytes())
        with self.assertRaises(FileExistsError):self.lib.reuse(ident,dest,lesson="B07",actor="artist")
        self.lib.reuse(ident,self.root/"next-lesson.svg",lesson="B08",actor="technical")
        self.assertEqual([r["lesson"] for r in self.lib.usage(ident)],["B07","B08"])
        self.lib.transition(ident,"RETIRED","owner","fixture retire")
        self.assertEqual(self.lib.search(),[])
        with self.assertRaises(ValueError):self.lib.reuse(ident,self.root/"other.svg",lesson="B08",actor="artist")
    def test_scope_and_parent(self):
        ident=self.add(scope="profile",key="teacher-a")["id"];self.approve(ident)
        self.assertEqual(self.lib.search(profile="teacher-b"),[])
        self.assertEqual(self.lib.search(profile="TEACHER-A")[0]["id"],ident)
        with self.assertRaises(ValueError):self.lib.reuse(ident,self.root/"x.svg",lesson="B07",actor="a",profile="teacher-b")
        with self.assertRaises(ValueError):self.add()
        self.svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><circle r="5"/></svg>')
        with self.assertRaises(ValueError):self.add(parent=ident)
        b=self.add(scope="profile",key="teacher-a",parent=ident)
        self.assertEqual(self.lib.row(b["id"])["parent"],ident)
    def test_integrity_and_metadata(self):
        with self.assertRaises(ValueError):self.add(rights="")
        a=self.add();self.approve(a["id"])
        p=self.lib.blob(self.lib.row(a["id"]));p.write_text("tampered")
        with self.assertRaises(ValueError):self.lib.reuse(a["id"],self.root/"bad.svg",lesson="B07",actor="a")
    def test_persistence(self):
        a=self.add();self.approve(a["id"])
        self.lib.close();self.lib=assets.Library(self.root/"store")
        self.assertEqual(self.lib.search()[0]["id"],a["id"])
if __name__=="__main__":unittest.main()
