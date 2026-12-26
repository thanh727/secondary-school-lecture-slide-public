import importlib.util
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("expert",ROOT/"skills/secondary-school-lecture-slide/scripts/expert_contract.py")
expert=importlib.util.module_from_spec(spec);spec.loader.exec_module(expert)

def close_fixture_period(period,count):
    a=period["activities"][-1];beats=a["beats"];summary,exit_slide=beats[-2]["slide"],beats[-1]["slide"]
    kids=beats[-1]["knowledge_ids"];obj=a["objective_ids"]
    sec=beats[-2]["seconds"]+beats[-1]["seconds"]
    beats[-2:]=[
      {"slide":summary,"seconds":sec//2,"kind":"SYNTHESIS","purpose":"Fixture summary","knowledge_ids":kids},
      {"slide":exit_slide,"seconds":sec//4,"kind":"EXIT_CHECK","purpose":"Fixture exit check","knowledge_ids":kids},
      {"slide":exit_slide,"seconds":sec-sec//2-sec//4,"kind":"NEXT_ACTION","purpose":"Fixture bridge/final action","knowledge_ids":[]}]
    n=period["number"]
    period["closure"]={"summary_slides":[summary],"key_points":[{"knowledge_ids":kids,"takeaway":"Synthetic takeaway"}],"check":{"question":"Fixture question","expected_response":"Fixture answer","objective_ids":obj},"next_action":"Fixture next or final action","next_period":n+1 if n<count else None}

def fixture(stage="FINAL"):
    d=expert.template("Công nghệ 6",6,stage)
    d["producer_actor_id"]="fixture-producer"
    d["sources"]=[{"id":k,"kind":kind,"reference":"Synthetic test fixture, not an actual source","locator":"fixture §1","checked_on":"2026-12-20","verified":True} for k,kind in [("cur","curriculum_subject"),("book","textbook"),("plan","school_plan")]]
    d["period_count"]=2;d["period_count_source_id"]="plan"
    d["objectives"]=[{"id":"a","statement":"Fixture A","source_id":"cur","locator":"fixture §1"},{"id":"b","statement":"Fixture B","source_id":"cur","locator":"fixture §2"}]
    d["knowledge_items"]=[{"id":f"k-{k}","depth":"CORE","statement":"Synthetic core","source_id":"book","locator":"fixture §1","objective_ids":[k],"teaching_intent":"Fixture explanation and practice"} for k in ("a","b")]
    d["planned_slide_count"]=40;d["actual_slide_count"]=40;d["deck_sha256"]="a"*64
    d["periods"]=[{"number":i,"minutes":45,"reserve_minutes":5,"reserve_reason":"Fixture reserve","activities":[{"minutes":40,"objective_ids":[k],"beats":[{"slide":j,"seconds":120,"kind":"EXPLAIN","purpose":"Fixture beat","knowledge_ids":[f"k-{k}"]} for j in range((i-1)*20+1,i*20+1)]}],"assessed_objective_ids":[k]} for i,k in ((1,"a"),(2,"b"))]
    for period in d["periods"]:close_fixture_period(period,d["period_count"])
    for c in d["checks"]:c.update(result="PASS",evidence="Synthetic criterion fixture")
    for i,r in enumerate(d["reviews"]):r.update(actor_id=f"fixture-reviewer-{i}",independence="INDEPENDENT",verdict="PASS",evidence="Synthetic review fixture")
    return d

class TestContract(unittest.TestCase):
    def test_profiles_and_invalid_subject(self):
        for name,expected in [("Công nghệ 6","technology"),("Toán","mathematics"),("KHTN","natural-sciences"),("Ngữ văn","literature")]:
            self.assertEqual(expert.route(name,6)["id"],expected)
        for name,grade in [("unknown",6),("Công nghệ 7",6),("Toán",10)]:
            with self.assertRaises(ValueError):expert.route(name,grade)
    def test_draft_holds(self):self.assertEqual(expert.validate(expert.template("Công nghệ",6,"PLAN"))["status"],"HOLD")
    def test_complete_structure(self):
        for stage in ("PLAN","FINAL"):
            self.assertEqual(expert.validate(fixture(stage))["status"],"STRUCTURALLY_COMPLETE")
    def test_curriculum_and_period_source(self):
        d=fixture();d["sources"][0]["kind"]="curriculum_general"
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["period_count_source_id"]="book"
        self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_objective_and_minutes(self):
        d=fixture();d["periods"][0]["activities"][0]["minutes"]=60
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["periods"][1]["assessed_objective_ids"]=[]
        self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_independence_and_technical(self):
        d=fixture();d["reviews"][0]["actor_id"]=d["producer_actor_id"]
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["checks"]=[c for c in d["checks"] if c["id"]!="TECHG-01"]
        self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_open_and_closed_findings(self):
        d=fixture();d["findings"]=[{"id":"x","severity":"MAJOR","status":"OPEN","evidence":"fixture error"}]
        self.assertEqual(expert.validate(d)["status"],"REVISE")
        d["findings"][0]["status"]="RESOLVED"
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d["findings"][0]["resolution_evidence"]="fixture after revision"
        self.assertEqual(expert.validate(d)["status"],"STRUCTURALLY_COMPLETE")
    def test_optional_video(self):
        normal=expert.template("Công nghệ",6,"FINAL")
        video=expert.template("Công nghệ",6,"FINAL",True)
        self.assertNotIn("VID-02",{c["id"] for c in normal["checks"]})
        self.assertIn("VID-02",{c["id"] for c in video["checks"]})
        self.assertIn("video",{r["lane"] for r in video["reviews"]})
        d=fixture();d["video_requested"]=True
        self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_visual_first_evidence_gates(self):
        for stage,ident in (("PLAN","VIS-03"),("FINAL","VIS-04")):
            d=fixture(stage)
            self.assertIn(ident,{c["id"] for c in d["checks"]})
            d["checks"]=[c for c in d["checks"] if c["id"]!=ident]
            self.assertEqual(expert.validate(d)["status"],"HOLD")
            d=fixture(stage)
            next(c for c in d["checks"] if c["id"]==ident)["result"]="FAIL"
            self.assertEqual(expert.validate(d)["status"],"REVISE")
    def test_animation_required_even_without_video(self):
        for stage,ident in (("PLAN","ANIM-01"),("FINAL","ANIM-02"),("FINAL","ANIM-03")):
            d=fixture(stage)
            self.assertFalse(d["video_requested"])
            self.assertIn(ident,{c["id"] for c in d["checks"]})
            d["checks"]=[c for c in d["checks"] if c["id"]!=ident]
            self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_exact_time_and_depth_coverage(self):
        d=fixture();d["periods"][0]["reserve_minutes"]=0
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["periods"][0]["activities"][0]["beats"][0]["seconds"]=119
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["knowledge_items"][0]["depth"]="EXTENSION"
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["knowledge_items"][0]["source_id"]="missing"
        self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_compact_deck_exception_and_real_count(self):
        d=fixture()
        for i,p in enumerate(d["periods"],1):
            a=p["activities"][0]
            a["beats"]=[{"slide":j,"seconds":240,"kind":"PRACTICE","purpose":"Synthetic sustained practice","knowledge_ids":[f"k-{a['objective_ids'][0]}"]} for j in range((i-1)*10+1,i*10+1)]
        for p in d["periods"]:close_fixture_period(p,d["period_count"])
        d["planned_slide_count"]=20;d["actual_slide_count"]=20
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        for p in d["periods"]:
            p["compact_plan_reason"]="Synthetic extended worksheet practice"
            p["compact_plan_approval"]="Synthetic owner approval receipt"
        self.assertEqual(expert.validate(d)["status"],"STRUCTURALLY_COMPLETE")
        d["actual_slide_count"]=19
        self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_duplicate_slide_and_appendix(self):
        d=fixture();d["periods"][0]["activities"][0]["beats"][1]["slide"]=1
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["knowledge_items"].append({"id":"extra","depth":"EXTENSION","statement":"Synthetic extension","source_id":"book","locator":"fixture locator","objective_ids":["a"],"teaching_intent":"Optional example"})
        d["planned_slide_count"]=41;d["actual_slide_count"]=41;d["appendix_slides"]=[{"slide":41,"purpose":"Optional extension","knowledge_ids":["extra"]}]
        self.assertEqual(expert.validate(d)["status"],"STRUCTURALLY_COMPLETE")
        d["appendix_slides"][0]["slide"]=40
        self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_new_depth_and_pacing_criteria(self):
        for stage,ident in (("PLAN","CUR-05"),("PLAN","SUB-04"),("FINAL","CUR-06")):
            d=fixture(stage)
            self.assertIn(ident,{c["id"] for c in d["checks"]})
            d["checks"]=[c for c in d["checks"] if c["id"]!=ident]
            self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_valid_revisit_and_activity_without_slide(self):
        d=fixture();a=d["periods"][0]["activities"][0]
        a["beats"][0]["seconds"]=60
        a["beats"].insert(1,{"slide":None,"seconds":30,"kind":"DISCUSS","purpose":"Discussion away from projection","knowledge_ids":["k-a"]})
        a["beats"].insert(2,{"slide":1,"seconds":30,"kind":"ASSESS","purpose":"Return to same slide","knowledge_ids":["k-a"]})
        self.assertEqual(expert.validate(d)["status"],"STRUCTURALLY_COMPLETE")
    def test_verify_actual_deck_hash_and_count(self):
        import tempfile,zipfile,hashlib
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"synthetic.pptx"
            with zipfile.ZipFile(f,"w") as z:
                z.writestr("ppt/presentation.xml",'<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:sldIdLst>'+''.join(f'<p:sldId id="{256+i}"/>' for i in range(40))+'</p:sldIdLst></p:presentation>')
            d=fixture();d["deck_sha256"]=hashlib.sha256(f.read_bytes()).hexdigest()
            self.assertEqual(expert.validate(d,f)["status"],"STRUCTURALLY_COMPLETE")
            d["deck_sha256"]="b"*64
            self.assertEqual(expert.validate(d,f)["status"],"HOLD")
    def test_per_period_closure_is_required(self):
        for i in (0,1):
            d=fixture();del d["periods"][i]["closure"]
            self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["periods"][0]["activities"][0]["beats"][-3]["kind"]="EXPLAIN"
        self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_closure_core_exit_and_bridge(self):
        d=fixture();d["periods"][0]["closure"]["key_points"]=[]
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["periods"][0]["closure"]["key_points"][0]["knowledge_ids"]=["k-b"]
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["periods"][0]["closure"]["check"]["objective_ids"]=["b"]
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["periods"][0]["closure"]["next_period"]=None
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["periods"][1]["closure"]["next_period"]=3
        self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_no_new_teaching_after_summary(self):
        d=fixture();d["periods"][0]["activities"][0]["beats"][-1]["kind"]="EXPLAIN"
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["periods"][0]["activities"][0]["beats"][-3]["knowledge_ids"]=["k-b"]
        self.assertEqual(expert.validate(d)["status"],"HOLD")
        d=fixture();d["periods"][0]["activities"][0]["beats"][-3]["slide"]=1
        d["periods"][0]["closure"]["summary_slides"]=[1]
        self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_single_period_and_closure_evidence(self):
        d=fixture();d["period_count"]=1;d["periods"]=d["periods"][:1];d["objectives"]=d["objectives"][:1];d["knowledge_items"]=d["knowledge_items"][:1]
        d["planned_slide_count"]=20;d["actual_slide_count"]=20;d["periods"][0]["closure"]["next_period"]=None
        self.assertEqual(expert.validate(d)["status"],"STRUCTURALLY_COMPLETE")
        for stage,ident in (("PLAN","CUR-07"),("FINAL","CUR-08")):
            d=fixture(stage);d["checks"]=[c for c in d["checks"] if c["id"]!=ident]
            self.assertEqual(expert.validate(d)["status"],"HOLD")
    def test_all_role_skills_and_unique_ids(self):
        roles=expert.load(expert.ROOT/"references/expert-standards.json")["roles"]
        self.assertEqual(len(roles),12)
        self.assertEqual({r["skill"] for r in roles},{p.parent.name for p in (ROOT/"skills").glob("*/SKILL.md")})
        ids=[c["id"] for r in roles for c in r["criteria"]]
        self.assertEqual(len(ids),len(set(ids)))

if __name__=="__main__":unittest.main()
