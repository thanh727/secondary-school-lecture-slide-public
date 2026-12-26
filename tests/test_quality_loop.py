import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/secondary-school-lecture-slide/scripts"))
import quality_loop as q
from test_expert_contract import fixture

class TestQualityLoop(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.loop=q.template("Công nghệ 6",6)
        self.loop.pop("edrp_journal")  # Exercise the pre-EDRP compatibility contract.
        self.loop.update(case_id="synthetic-benchmark",production_actors=["fixture-producer","artist"])
    def tearDown(self):self.tmp.cleanup()
    def write(self,name,data):
        p=self.root/name
        if isinstance(data,dict):p.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
        else:p.write_bytes(data)
        return {"path":name,"sha256":q.file_sha(p)}
    def deck(self,name,marker):
        p=self.root/name
        with zipfile.ZipFile(p,"w") as z:
            z.writestr("ppt/presentation.xml",'<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:sldIdLst>'+''.join(f'<p:sldId id="{256+i}"/>' for i in range(40))+'</p:sldIdLst></p:presentation>')
            z.writestr("synthetic-marker.txt",marker)
        return {"path":name,"sha256":q.file_sha(p)}
    def round(self,stage,*,findings=None,actions=None,resolutions=None,below=None,contract_mut=None,previous_artifacts=None):
        r=q.round_template(self.loop,stage);rid=r["round_id"]
        d=fixture(stage)
        d["video_requested"]=self.loop["video_requested"]
        if self.loop["video_requested"]:
            template=q.expert.template(d["subject"],d["grade"],stage,True)
            d["checks"]=template["checks"];d["reviews"]=template["reviews"]
            for c in d["checks"]:c.update(result="PASS",evidence="Synthetic criterion")
            for i,x in enumerate(d["reviews"]):x.update(actor_id=f"fixture-reviewer-{i}",independence="INDEPENDENT",verdict="PASS",evidence="Synthetic review fixture")
        if previous_artifacts is not None:
            r["artifacts"]=copy.deepcopy(previous_artifacts)
        elif stage=="PLAN":r["artifacts"]=[{"id":"plan",**self.write(rid+".md",rid.encode())}]
        else:
            r["artifacts"]=[{"id":"deck",**self.deck(rid+".pptx",rid)}]
            for ident in ("render_manifest","asset_manifest","animation_evidence"):
                r["artifacts"].append({"id":ident,**self.write(rid+"-"+ident+".json",{"synthetic":True})})
            if self.loop["video_requested"]:
                for ident,ext in (("video",".mp4"),("video_script",".json"),("video_report",".json"),("video_captions",".srt"),("video_audio",".wav")):
                    r["artifacts"].append({"id":ident,**self.write(rid+"-"+ident+ext,b"synthetic only")})
        r["revision_note"]="Synthetic revision"
        if stage=="FINAL":
            r["plan_round_id"]=next(x["round_id"] for x in reversed(self.loop["rounds"]) if x["stage"]=="PLAN")
            d["deck_sha256"]=next(a["sha256"] for a in r["artifacts"] if a["id"]=="deck")
        r["findings"]=findings or [];r["actions"]=actions or [];r["resolutions"]=resolutions or []
        # Dossier finding list mirrors loop current/historical mandatory issues used in tests.
        for f in r["findings"]:
            d["findings"].append({"id":f["id"],"severity":f["severity"],"status":"OPEN","evidence":"Synthetic finding"})
        for res in r["resolutions"]:
            if res["status"]=="RESOLVED":
                d["findings"].append({"id":res["finding_id"],"severity":"MAJOR","status":"RESOLVED","evidence":"Synthetic finding","resolution_evidence":"Synthetic check"})
        if below:
            for c in d["checks"]:
                if c["id"]==below:c["result"]="FAIL"
        if contract_mut:contract_mut(d)
        r["contract"]=self.write(rid+"-contract.json",d)
        _,sha=q.artifacts(r,self.root)
        ids={x["lane"]:x["actor_id"] for x in d["reviews"] if x["stage"]==stage}
        for card in ("self_assessment","independent_assessment"):
            r[card]["bundle_sha256"]=sha
            for x in r[card]["items"]:
                x.update(score=3 if x["id"]==below else 4,evidence="Synthetic score evidence",
                         actor_id="fixture-producer" if card=="self_assessment" else ids[q.lane_for(x["role"],stage)])
        for res in r["resolutions"]:
            res["bundle_sha256"]=sha
            if "actor_id" not in res:res["actor_id"]=ids["curriculum"]
        self.loop["rounds"].append(r)
        return r
    def validate(self):return q.validate(self.loop,self.root)
    def finding(self,ident="f1",criterion="CUR-01",required=True,severity="MAJOR"):
        return {"id":ident,"criterion_id":criterion,"required":required,"severity":severity,
                "location":"fixture slide/section","evidence":"synthetic issue","expected":"standard",
                "action":"synthetic correction"}
    def action(self,ident="f1",kind="SUBSTANTIVE"):
        return {"finding_id":ident,"actor_id":"fixture-producer","kind":kind,"before":"synthetic before",
                "after":"synthetic after","evidence":"synthetic delta","learning_ref":"synthetic observation"}
    def resolution(self,ident="f1",**extra):
        return {"finding_id":ident,"status":"RESOLVED","evidence":"synthetic independent recheck",**extra}
    def test_new_loop_requires_exact_edrp_gate(self):
        import edrp
        self.loop["edrp_journal"] = "edrp-journal.json"
        r = self.round("PLAN")
        self.assertEqual(self.validate()["status"], "HOLD")
        policy = {"gates":["PLAN","FINAL"],"reviewers":["reviewer"],"specialists":{"visual":["artist"]}}
        seal = self.write("independent-review.json", {"result":"accepted PLAN"})
        exact = r["artifacts"][0] | {"version":"1"}
        self.write("edrp-journal.json", {"schema":edrp.SCHEMA,"policy":policy,"events":[
            {"type":"pass","gate":"PLAN","reviewer":"reviewer","proof":seal,"artifacts":[exact]}]})
        self.assertEqual(self.validate()["status"], "CONTINUE")
        (self.root/exact["path"]).write_text("Changed")
        self.assertEqual(self.validate()["status"], "HOLD")

    def test_plan_final_clean_and_video(self):
        self.round("PLAN")
        self.assertEqual(self.validate()["status"],"CONTINUE")
        self.round("FINAL")
        self.assertEqual(self.validate()["status"],"OWNER_REVIEW_PENDING")
        self.loop=q.template("Công nghệ 6",6,True);self.loop.pop("edrp_journal");self.loop.update(case_id="video-fixture",production_actors=["fixture-producer"])
        self.round("PLAN");self.round("FINAL")
        self.assertEqual(self.validate()["status"],"OWNER_REVIEW_PENDING")
        self.loop["rounds"][-1]["artifacts"].pop()
        self.assertEqual(self.validate()["status"],"HOLD")
    def test_required_revise_and_independent_resolution(self):
        self.round("PLAN",findings=[self.finding()],below="CUR-01")
        self.assertEqual(self.validate()["status"],"REVISE")
        self.round("PLAN",actions=[self.action()],resolutions=[self.resolution()])
        self.assertEqual(self.validate()["status"],"CONTINUE")
        self.round("FINAL")
        r=self.validate();self.assertEqual(r["status"],"OWNER_REVIEW_PENDING")
        self.assertEqual(r["finding_history"]["f1"]["state"],"RESOLVED")
    def test_no_silent_drop_and_no_self_approval(self):
        self.round("PLAN",findings=[self.finding()],below="CUR-01")
        self.round("PLAN") # drops issue and scores 4
        self.assertEqual(self.validate()["status"],"HOLD")
        self.assertEqual(self.validate()["finding_history"]["f1"]["state"],"OPEN")
        self.loop["rounds"].pop()
        self.round("PLAN",actions=[self.action()],resolutions=[self.resolution(actor_id="fixture-producer")])
        self.assertEqual(self.validate()["status"],"HOLD")
        self.assertEqual(self.validate()["finding_history"]["f1"]["state"],"OPEN")
    def test_below_standard_requires_finding(self):
        self.round("PLAN",below="CUR-01")
        self.assertEqual(self.validate()["status"],"HOLD")
    def test_optional_defer_and_required_cannot_defer(self):
        self.round("PLAN",findings=[self.finding(required=False,severity="SUGGESTION")],
                   resolutions=[self.resolution(status="DEFERRED",reason="synthetic optional preference")])
        r=self.validate();self.assertEqual(r["status"],"CONTINUE")
        self.assertEqual(r["finding_history"]["f1"]["state"],"DEFERRED")
        self.loop["rounds"].clear()
        self.round("PLAN",findings=[self.finding()],
                   resolutions=[self.resolution(status="DEFERRED",reason="not permitted")])
        with self.assertRaises(ValueError):self.validate()
    def test_no_stale_bundle_or_mutated_history(self):
        self.round("PLAN");self.round("FINAL")
        r=self.loop["rounds"][-1];r["self_assessment"]["bundle_sha256"]="0"*64
        self.assertEqual(self.validate()["status"],"HOLD")
        self.loop["rounds"][0]["revision_note"]="tampered chain"
        with self.assertRaises(ValueError):self.validate()
    def test_artifact_modification_and_actor_separation(self):
        self.round("PLAN");r=self.round("FINAL")
        p=self.root/r["artifacts"][0]["path"];p.write_bytes(b"tampered")
        self.assertEqual(self.validate()["status"],"HOLD")
        self.loop["rounds"].pop()
        self.round("FINAL")
        self.loop["production_actors"].append("fixture-reviewer-2")
        self.assertEqual(self.validate()["status"],"HOLD")
    def test_same_bundle_cannot_claim_substantive_fix(self):
        r=self.round("PLAN",findings=[self.finding()],below="CUR-01")
        self.round("PLAN",actions=[self.action()],resolutions=[self.resolution()],previous_artifacts=r["artifacts"])
        result=self.validate()
        self.assertEqual(result["status"],"HOLD")
        self.assertEqual(result["finding_history"]["f1"]["state"],"OPEN")
    def test_material_replan_required(self):
        self.round("PLAN")
        self.round("FINAL",contract_mut=lambda d:d["knowledge_items"][0].update(statement="changed core"))
        self.assertEqual(self.validate()["status"],"HOLD")
    def test_persistent_cause(self):
        self.round("PLAN",findings=[self.finding()],below="CUR-01")
        def still_open(d):d["findings"]=[{"id":"f1","severity":"MAJOR","status":"OPEN","evidence":"still synthetic"}]
        self.round("PLAN",below="CUR-01",contract_mut=still_open)
        r=self.round("PLAN",below="CUR-01",contract_mut=still_open)
        self.assertEqual(self.validate()["status"],"HOLD")
        r["recovery"]=[{"finding_id":"f1","root_cause":"synthetic cause","alternative_strategy":"different approach","evidence":"synthetic evidence"}]
        self.assertEqual(self.validate()["status"],"REVISE")
    def test_hold_no_approval_and_missing_learning(self):
        self.round("PLAN",findings=[self.finding()],below="CUR-01")
        a=self.action();a.pop("learning_ref")
        self.round("PLAN",actions=[a],resolutions=[self.resolution()])
        self.assertEqual(self.validate()["status"],"HOLD")
        self.assertEqual(self.validate()["finding_history"]["f1"]["state"],"OPEN")
    def test_append_resumable_hold_and_no_history_overwrite(self):
        self.round("PLAN")
        draft=self.round("FINAL")
        draft["artifacts"]=[x for x in draft["artifacts"] if x["id"]!="render_manifest"]
        _,sha=q.artifacts(draft,self.root)
        for card in ("self_assessment","independent_assessment"):draft[card]["bundle_sha256"]=sha
        self.loop["rounds"].pop()
        ledger=self.root/"loop.json";ledger.write_text(json.dumps(self.loop))
        roundfile=self.root/"round.json";roundfile.write_text(json.dumps(draft))
        result=q.append_round(ledger,roundfile)
        self.assertEqual(result["status"],"HOLD")
        self.loop=q.expert.load(ledger)
        self.assertEqual(len(self.loop["rounds"]),2)
        self.round("FINAL")
        self.assertEqual(self.validate()["status"],"OWNER_REVIEW_PENDING")
        with self.assertRaises(ValueError):q.append_round(ledger,roundfile)
        self.assertEqual(len(q.expert.load(ledger)["rounds"]),2)
    def test_final_without_accepted_plan_and_wrong_lane(self):
        self.round("PLAN")
        r=self.round("FINAL")
        r["independent_assessment"]["items"][0]["actor_id"]="fixture-reviewer-3"
        self.assertEqual(self.validate()["status"],"HOLD")
        # A newly introduced PLAN invalidates the previously accepted plan.
        self.round("PLAN",findings=[self.finding(ident="p2")],below="CUR-01")
        self.round("FINAL")
        self.assertEqual(self.validate()["status"],"HOLD")
if __name__=="__main__":unittest.main()
