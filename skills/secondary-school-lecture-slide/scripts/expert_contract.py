#!/usr/bin/env python3
"""Profile routing and structural expert-dossier validation; not pedagogical certification."""
import argparse
import datetime
import hashlib
import zipfile
import xml.etree.ElementTree as ET
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
def load(path): return json.loads(path.read_text(encoding="utf-8"))
def key(s):
    return " ".join("".join(c for c in unicodedata.normalize("NFD",s.casefold().replace("đ","d")) if unicodedata.category(c)!="Mn").replace(","," ").split())
def route(subject,grade):
    if type(grade) is not int or grade not in (6,7,8,9):raise ValueError("THCS grade must be 6–9")
    s=key(subject);m=re.search(r"\s([6-9])$",s)
    if m:
        if int(m.group(1))!=grade:raise ValueError("Subject label and grade conflict")
        s=s[:m.start()]
    profiles=load(ROOT.parent/"lesson-subject-expert/references/subject-profiles.json")["profiles"]
    matches=[p for p in profiles if s in {key(x) for x in [p["title"],p["id"],*p["aliases"]]} and grade in p["grades"]]
    if len(matches)!=1:raise ValueError("Unknown or ambiguous subject; confirm specialization instead of using generic fallback")
    return matches[0]
def criteria(p,stage,video=False):
    result={c["id"]:{**c,"role":r["id"]} for r in load(ROOT/"references/expert-standards.json")["roles"] for c in r["criteria"] if (not r.get("optional_capability") or video) and (c["stage"]=="PLAN" or stage=="FINAL")}
    if stage=="FINAL":result.update({c["id"]:{**c,"role":"subject"} for c in p["checks"]})
    return result
def lanes(stage,video=False):return [("PLAN","curriculum"),("PLAN","subject")]+([("FINAL","curriculum"),("FINAL","subject"),("FINAL","visual_technical")] if stage=="FINAL" else [])+([("FINAL","video")] if stage=="FINAL" and video else [])
def template(subject,grade,stage,video=False):
    p=route(subject,grade)
    return {"mode":"DEVELOP","video_requested":video,"stage":stage,"subject":subject,"grade":grade,"profile_id":p["id"],"producer_actor_id":"","sources":[],"period_count":None,"period_count_source_id":"","objectives":[],"knowledge_items":[],"planned_slide_count":None,"appendix_slides":[],"actual_slide_count":None,"deck_sha256":"","periods":[],"checks":[{"id":k,"role":v["role"],"result":"UNVERIFIED","evidence":""} for k,v in criteria(p,stage,video).items()],"reviews":[{"stage":s,"lane":l,"actor_id":"","independence":"UNVERIFIED","verdict":"HOLD","evidence":""} for s,l in lanes(stage,video)],"findings":[]}
def validate(d,deck=None):
    p=route(d["subject"],d["grade"]);stage=d["stage"]
    if d.get("mode") not in ("DEVELOP","CREATE","OPTIMIZE") or stage not in ("PLAN","FINAL"):raise ValueError("Unsupported full contract mode/stage")
    hold=[];revise=[]
    video=d.get("video_requested",False)
    if type(video) is not bool:raise ValueError("video_requested must be boolean")
    def text(s):return isinstance(s,str) and bool(s.strip())
    def need(ok,msg):
        if not ok:hold.append(msg)
    def pos(i):return type(i) is int and i>0
    need(d.get("profile_id")==p["id"],"Wrong subject profile")
    sources={}
    for s in d.get("sources",[]):
        ident=s.get("id");date=False
        try:datetime.date.fromisoformat(s.get("checked_on",""));date=True
        except (TypeError,ValueError):pass
        if text(ident) and ident not in sources and s.get("verified") is True and text(s.get("reference")) and text(s.get("locator")) and date:sources[ident]=s
        else:hold.append(f"Source incomplete, duplicate or unverified: {ident}")
    kinds={s.get("kind") for s in sources.values()}
    need("curriculum_subject" in kinds,"Verified subject programme missing")
    need("textbook" in kinds,"Verified textbook edition missing")
    count=d.get("period_count")
    need(pos(count),"Confirmed period count missing")
    need(sources.get(d.get("period_count_source_id"),{}).get("kind") in ("school_plan","teacher_confirmation"),"Verified period source missing")
    objectives=set()
    for o in d.get("objectives",[]):
        ident=o.get("id")
        if not text(ident) or ident in objectives:hold.append("Empty/duplicate objective");continue
        objectives.add(ident)
        need(o.get("source_id") in sources and text(o.get("statement")) and text(o.get("locator")),f"Unsourced objective {ident}")
    need(bool(objectives),"No sourced objectives")
    periods=d.get("periods",[])
    if pos(count):need([x.get("number") for x in periods]==list(range(1,count+1)),"Missing/duplicate/unordered periods")
    active=set();assessed=set()
    # Content depth map: every objective has sourced core knowledge and an explicit treatment.
    knowledge={};core_objectives=set()
    for item in d.get("knowledge_items",[]):
        ident=item.get("id");depth=item.get("depth");obj=set(item.get("objective_ids",[]))
        if not text(ident) or ident in knowledge:
            hold.append("Missing/duplicate knowledge ID");continue
        knowledge[ident]=item
        need(depth in ("CORE","SUPPORT","EXTENSION"),f"Invalid knowledge depth {ident}")
        need(bool(obj) and obj<=objectives,f"Missing/unknown knowledge objective: {ident}")
        need(item.get("source_id") in sources and text(item.get("locator")) and text(item.get("statement")) and text(item.get("teaching_intent")),f"Unverified knowledge detail/source {ident}")
        if depth=="CORE":core_objectives.update(obj)
    need(bool(knowledge) and objectives<=core_objectives,"Sourced objective without core knowledge item")
    planned=d.get("planned_slide_count")
    need(pos(planned),"Planned slide count missing")
    taught=set();body_taught=set();introduced=[];seen_slides=set()
    closure_order={"SYNTHESIS":0,"EXIT_CHECK":1,"NEXT_ACTION":2}
    beat_kinds={"EXPLAIN","OBSERVE","DISCUSS","PRACTICE","ASSESS","TRANSITION","MEDIA"}|set(closure_order)
    for period in periods:
        n=period.get("number");minutes=period.get("minutes");total=0;period_slides=set()
        period_beats=[];prior_slides=set(seen_slides);period_objectives=set()
        need(pos(minutes),f"Unverified duration: period {n}");need(bool(period.get("activities")),f"No activities: period {n}")
        reserve=period.get("reserve_minutes")
        reserve_valid=type(reserve) is int and reserve>=0
        need(reserve_valid,f"Missing/invalid reserve: period {n}")
        if reserve_valid and reserve:need(text(period.get("reserve_reason")),f"Reserve reason missing: period {n}")
        for a in period.get("activities",[]):
            m=a.get("minutes");need(pos(m),f"Invalid duration: period {n}")
            if pos(m):total+=m
            ids=set(a.get("objective_ids",[]));need(ids<=objectives,"Unknown objective in activity");active.update(ids);period_objectives.update(ids)
            beats=a.get("beats",[]);sec=0;beat_objectives=set()
            need(bool(beats),f"Missing timed slide/activity beats: period {n}")
            for b in beats:
                period_beats.append(b)
                duration=b.get("seconds")
                need(pos(duration),f"Invalid beat duration: period {n}")
                if pos(duration):sec+=duration
                need(b.get("kind") in beat_kinds and text(b.get("purpose")),f"Unspecified beat purpose/kind: period {n}")
                slide=b.get("slide")
                need("slide" in b and (slide is None or pos(slide)),f"Invalid beat slide: period {n}")
                if pos(slide):
                    period_slides.add(slide)
                    if slide not in seen_slides:
                        introduced.append(slide);seen_slides.add(slide)
                kids=set(b.get("knowledge_ids",[]))
                need(kids<=set(knowledge),f"Unknown knowledge item in beat: period {n}")
                for k in kids & set(knowledge):
                    beat_objectives.update(knowledge[k].get("objective_ids",[]))
                taught.update(kids)
            need(ids<=beat_objectives,f"Activity objective has no detailed knowledge beat: period {n}")
            need(not pos(m) or sec==m*60,f"Beat seconds do not match activity minutes: period {n}")
        need(not pos(minutes) or not reserve_valid or total+reserve==minutes,f"Activities + reserve must fill exact period duration: {n}")
        if pos(minutes) and minutes>=40 and len(period_slides)<=10:
            need(text(period.get("compact_plan_reason")) and text(period.get("compact_plan_approval")),f"Compact deck (<=10 slides) requires specific reason and teacher approval: period {n}")
        ids=set(period.get("assessed_objective_ids",[]));need(ids<=objectives,"Unknown assessment objective");assessed.update(ids)
        # A period is a complete teaching unit. The closing sequence cannot introduce new teaching.
        closing=False;last_phase=-1;phases=set();body_items=set();body_slides=set()
        summary_slides=[];summary_items=set();exit_objectives=set()
        for b in period_beats:
            kind=b.get("kind");kids=set(b.get("knowledge_ids",[]));slide=b.get("slide")
            if kind in closure_order:
                closing=True
                phase=closure_order[kind]
                need(phase>=last_phase,f"Closure sequence out of order: period {n}")
                last_phase=max(phase,last_phase);phases.add(kind)
                need(kids<=body_items,f"Closure introduces untaught knowledge: period {n}")
                if kind=="SYNTHESIS":
                    need(pos(slide),f"Synthesis requires a visible summary slide: period {n}")
                    if pos(slide) and slide not in summary_slides:summary_slides.append(slide)
                    summary_items.update(kids)
                elif kind=="EXIT_CHECK":
                    for k in kids & set(knowledge):exit_objectives.update(knowledge[k].get("objective_ids",[]))
            elif closing:
                need(kind=="TRANSITION" and kids<=body_items,f"New teaching after period closure: period {n}")
            else:
                if pos(slide):body_slides.add(slide)
                if kind!="TRANSITION":body_items.update(kids)
        body_taught.update(body_items)
        need(phases==set(closure_order),f"Missing timed synthesis/exit check/next action: period {n}")
        need(bool(summary_slides) and not(set(summary_slides)&(body_slides|prior_slides)),f"Synthesis must use a dedicated new slide in this period: {n}")
        cl=period.get("closure",{})
        if not isinstance(cl,dict):cl={}
        need(cl.get("summary_slides")==summary_slides,f"Closure summary slides do not match timed synthesis: period {n}")
        points=cl.get("key_points",[]);point_items=set()
        need(bool(points),f"Missing concise takeaways: period {n}")
        for point in points:
            kids=set(point.get("knowledge_ids",[]))
            need(bool(kids) and kids<=body_items and text(point.get("takeaway")),f"Unsourced or untaught takeaway: period {n}")
            point_items.update(kids)
        period_core={k for k in body_items & set(knowledge) if knowledge[k].get("depth")=="CORE"}
        need(bool(period_core) and period_core<=point_items<=summary_items,f"Summary omits CORE or mapped takeaways: period {n}")
        check=cl.get("check",{})
        if not isinstance(check,dict):check={}
        check_ids=set(check.get("objective_ids",[]))
        need(text(check.get("question")) and text(check.get("expected_response")) and bool(check_ids) and check_ids<=period_objectives & ids & exit_objectives,f"Missing or unaligned exit check: period {n}")
        expected_next=n+1 if pos(n) and pos(count) and n<count else None
        need("next_period" in cl and cl["next_period"]==expected_next and text(cl.get("next_action")),f"Missing or incorrect next-period connection/final action: period {n}")
    need(objectives<=active and objectives<=assessed,"Sourced objective without activity or assessment")
    core={k for k,v in knowledge.items() if v.get("depth")=="CORE"}
    need(core<=body_taught,"Core knowledge absent from timed main body (cannot be taught only during closure)")
    extra=[];extra_items=set()
    for a in d.get("appendix_slides",[]):
        sid=a.get("slide");kids=set(a.get("knowledge_ids",[]))
        need(pos(sid) and text(a.get("purpose")) and kids<=set(knowledge),"Malformed optional appendix slide")
        if pos(sid):extra.append(sid)
        extra_items.update(kids)
    need(set(knowledge)<=taught|extra_items,"Planned knowledge missing from lesson and appendix")
    if pos(planned):
        need(introduced+extra==list(range(1,planned+1)),"Slide plan must cover numbered deck in first-use order, with optional appendix last")
    if stage=="FINAL":
        need(pos(d.get("actual_slide_count")) and d.get("actual_slide_count")==planned,"Final slide count differs from planned storyboard")
        need(isinstance(d.get("deck_sha256"),str) and re.fullmatch("[0-9a-f]{64}",d["deck_sha256"]) is not None,"Final PPTX SHA-256 missing or invalid")
    if deck is not None:
        if stage!="FINAL":raise ValueError("--deck only applies to FINAL audit")
        with Path(deck).open("rb") as f:actual_hash=hashlib.file_digest(f,"sha256").hexdigest()
        with zipfile.ZipFile(deck) as z:
            root=ET.fromstring(z.read("ppt/presentation.xml"))
            slide_ids=root.find("{http://schemas.openxmlformats.org/presentationml/2006/main}sldIdLst")
            actual=len(slide_ids) if slide_ids is not None else 0
        need(actual_hash==d.get("deck_sha256"),"Final PPTX file hash differs from dossier")
        need(actual==d.get("actual_slide_count"),"Final PPTX actual count differs from dossier")
    checks={}
    for c in d.get("checks",[]):
        ident=c.get("id")
        if not text(ident) or ident in checks:hold.append("Missing/duplicate check ID")
        checks[ident]=c
    for ident,standard in criteria(p,stage,video).items():
        c=checks.get(ident,{})
        if c.get("result")=="FAIL":revise.append(f"Failed criterion {ident}")
        else:need(c.get("result")=="PASS" and text(c.get("evidence")) and c.get("role")==standard["role"],f"Unverified criterion {ident}")
    producer=d.get("producer_actor_id");need(text(producer),"Producer unidentified")
    reviews={}
    for r in d.get("reviews",[]):
        k=(r.get("stage"),r.get("lane"));need(k not in reviews,"Duplicate review lane");reviews[k]=r
    for s,l in lanes(stage,video):
        r=reviews.get((s,l),{})
        if r.get("verdict")=="REVISE":revise.append(f"{s}/{l} requests revision")
        need(r.get("verdict") in ("PASS","REVISE") and text(r.get("evidence")),f"{s}/{l} review incomplete")
        need(r.get("independence")=="INDEPENDENT" and text(r.get("actor_id")) and r.get("actor_id")!=producer,f"{s}/{l} independent reviewer missing")
    for s in ("PLAN","FINAL"):
        ids=[reviews.get((ss,l),{}).get("actor_id") for ss,l in lanes(stage,video) if ss==s];need(len(ids)==len(set(ids)),f"{s} review lanes share actor")
    for f in d.get("findings",[]):
        severity=f.get("severity");status=f.get("status")
        need(text(f.get("id")) and text(f.get("evidence")) and status in ("OPEN","RESOLVED") and severity in ("BLOCKER","MAJOR","MINOR","SUGGESTION"),"Malformed finding")
        if status=="RESOLVED":need(text(f.get("resolution_evidence")),f"Closed finding missing evidence: {f.get('id')}")
        elif severity in ("BLOCKER","MAJOR"):revise.append(f"Unresolved {severity}: {f.get('id')}")
    return {"status":"HOLD" if hold else "REVISE" if revise else "STRUCTURALLY_COMPLETE","hold":hold,"revise":revise,"profile":p["id"],"limitations":"Evidence-presence audit only, not verification of evidence truth, actual independence or teaching quality."}
def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    for name in ("route","template"):
        c=sub.add_parser(name);c.add_argument("--subject",required=True);c.add_argument("--grade",type=int,required=True)
        if name=="template":
            c.add_argument("--stage",choices=("PLAN","FINAL"),required=True);c.add_argument("--video",action="store_true")
    c=sub.add_parser("validate");c.add_argument("file",type=Path);c.add_argument("--deck",type=Path);a=parser.parse_args()
    try:
        result=route(a.subject,a.grade) if a.command=="route" else template(a.subject,a.grade,a.stage,a.video) if a.command=="template" else validate(load(a.file),a.deck)
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 1 if a.command=="validate" and result["status"]!="STRUCTURALLY_COMPLETE" else 0
    except (ValueError,KeyError,TypeError,AttributeError,OSError,zipfile.BadZipFile,ET.ParseError) as e:print(f"Contract audit failed: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
