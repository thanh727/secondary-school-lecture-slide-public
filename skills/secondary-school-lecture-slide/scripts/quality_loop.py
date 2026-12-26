#!/usr/bin/env python3
"""Audit a versioned PLAN/FINAL quality-improvement history; never certify evidence truth."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
import re
import sys

import expert_contract as expert
from file_lock import file_lock

SCHEMA = 1
SEVERITIES = {"BLOCKER", "MAJOR", "MINOR", "SUGGESTION"}
HALTS = {"MISSING_SOURCE", "OWNER_DECISION", "TECHNICAL_BLOCKER", "RESOURCE_LIMIT"}
SHA = re.compile(r"^[0-9a-f]{64}$")


def text(v):
    return isinstance(v, str) and bool(v.strip())


def digest(v):
    return hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def file_sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def checked_ref(ref, base):
    if not isinstance(ref, dict) or not text(ref.get("path")) or not SHA.fullmatch(str(ref.get("sha256", ""))):
        raise ValueError("File reference requires path and SHA-256")
    path = (base / ref["path"]).resolve()
    if not path.is_file() or file_sha(path) != ref["sha256"]:
        raise ValueError("Missing or modified snapshot: " + str(ref["path"]))
    return path


def artifacts(round_, base):
    records = {}
    for a in round_.get("artifacts", []):
        ident = a.get("id")
        if not text(ident) or ident in records:
            raise ValueError("Missing/duplicate artifact ID")
        records[ident] = (checked_ref(a, base), a["sha256"])
    return records, digest({name: sha for name, (_, sha) in records.items()})


def template(subject, grade, video=False, mode="DEVELOP"):
    profile = expert.route(subject, grade)
    if mode not in {"DEVELOP", "CREATE", "OPTIMIZE"}:
        raise ValueError("Full quality loop is for DEVELOP/CREATE/major OPTIMIZE")
    return {"schema_version": SCHEMA, "case_id": "", "mode": mode,
            "subject": subject, "grade": grade, "profile_id": profile["id"],
            "video_requested": video, "production_actors": [], "rounds": [],
            "edrp_journal": "edrp-journal.json"}


def lane_for(role, stage):
    if role=="subject":return "subject"
    if stage=="FINAL" and role=="video":return "video"
    if stage=="FINAL" and role in {"visual","illustrator","technical","assets","animation"}:return "visual_technical"
    return "curriculum"


def round_template(loop, stage):
    if stage not in {"PLAN", "FINAL"}:
        raise ValueError("Invalid stage")
    criteria = expert.criteria(expert.route(loop["subject"], loop["grade"]),
                               stage, loop["video_requested"])
    prev = loop.get("rounds", [])
    def card():
        return {"bundle_sha256": "", "items": [
            {"id": k, "role": c["role"], "actor_id": "", "score": None, "evidence": ""}
            for k, c in criteria.items()]}
    refs = [{"id": "plan" if stage == "PLAN" else "deck", "path": "", "sha256": ""}]
    if stage=="FINAL":
        refs.extend({"id":ident,"path":"","sha256":""} for ident in ("render_manifest","asset_manifest","animation_evidence"))
        if loop["video_requested"]:
            refs.extend({"id":ident,"path":"","sha256":""} for ident in ("video","video_script","video_report","video_captions","video_audio"))
    return {"round_id": f"R{len(prev)}", "stage": stage,
            "previous_round_sha256": digest(prev[-1]) if prev else None,
            "plan_round_id": None, "revision_note": "",
            "artifacts": refs, "contract": {"path": "", "sha256": ""},
            "self_assessment": card(), "independent_assessment": card(),
            "findings": [], "actions": [], "resolutions": [], "recovery": [],
            "halt": None}


def plan_scope(d):
    # Layout/timing refinement is allowed, but changing confirmed learning scope
    # or period allocation requires a new PLAN review.
    core=[k for k in d.get("knowledge_items",[]) if k.get("depth")=="CORE"]
    obj=d.get("objectives",[])
    source_ids={k.get("source_id") for k in core+obj}|{d.get("period_count_source_id")}
    sources=[{k:v for k,v in x.items() if k!="checked_on"} for x in d.get("sources",[]) if x.get("id") in source_ids or x.get("kind") in {"textbook","curriculum_subject"}]
    periods=[{"number":x.get("number"),"minutes":x.get("minutes"),
              "objective_ids":sorted({o for a in x.get("activities",[]) for o in a.get("objective_ids",[])}),
              "assessed_objective_ids":sorted(x.get("assessed_objective_ids",[]))} for x in d.get("periods",[])]
    return digest({"period_count":d.get("period_count"),"period_count_source_id":d.get("period_count_source_id"),
                   "core":sorted([{k:x.get(k) for k in ("id","depth","statement","source_id","locator","objective_ids")} for x in core],key=lambda x:x["id"]),"objectives":sorted(obj,key=lambda x:x["id"]),
                   "sources":sorted(sources,key=lambda x:x["id"]),"periods":periods})


def validate(loop, base=Path(".")):
    """Return derived status. Incomplete rounds are HOLD; no claimed verdict is accepted."""
    if loop.get("schema_version") != SCHEMA:
        raise ValueError("Unsupported quality-loop schema")
    p = expert.route(loop["subject"], loop["grade"])
    mode = loop.get("mode")
    video = loop.get("video_requested")
    if mode not in {"DEVELOP", "CREATE", "OPTIMIZE"} or type(video) is not bool:
        raise ValueError("Invalid mode or video_requested")
    if loop.get("profile_id") != p["id"] or not text(loop.get("case_id")):
        raise ValueError("Wrong subject profile or missing case_id")
    actors = loop.get("production_actors", [])
    if not isinstance(actors, list) or not actors or not all(text(a) for a in actors) or len(set(actors)) != len(actors):
        raise ValueError("Register all distinct production actor IDs")
    producers = set(actors)
    rounds = loop.get("rounds", [])
    if not isinstance(rounds, list):
        raise ValueError("Rounds must be an ordered list")

    reports = []
    history = {}  # all findings, immutable creation data + derived state
    rounds_seen = set()
    accepted_plan = None
    previous = None
    previous_bundle = None
    previous_contract = None
    # An actor who participated in any product revision cannot certify independence.
    # This relies on truthful registration; a structural audit is not identity attestation.
    for r in rounds:
        rid, stage = r.get("round_id"), r.get("stage")
        if not text(rid) or rid in rounds_seen or stage not in {"PLAN", "FINAL"}:
            raise ValueError("Missing/duplicate round ID or invalid stage")
        if r.get("previous_round_sha256") != (digest(previous) if previous else None):
            raise ValueError(f"{rid}: broken previous-round hash chain")
        if previous and not text(r.get("revision_note")):
            raise ValueError(f"{rid}: missing revision note")
        rounds_seen.add(rid)
        hold, revise = [], []
        req = expert.criteria(p, stage, video)
        scope = set(req)
        if stage == "PLAN":
            if r.get("plan_round_id") is not None:
                raise ValueError(f"{rid}: PLAN must not claim a parent accepted PLAN")
            accepted_plan = None  # a re-plan invalidates prior approval for new FINAL
        elif accepted_plan is None or r.get("plan_round_id") != accepted_plan:
            hold.append("FINAL must link latest independently passed PLAN round")

        try:
            refs, bundle_sha = artifacts(r, base)
            required = {"plan"} if stage == "PLAN" else {"deck","render_manifest","asset_manifest","animation_evidence"}
            if stage=="FINAL" and video:
                required|={"video","video_script","video_report","video_captions","video_audio"}
            primary="plan" if stage=="PLAN" else "deck"
            if primary not in refs:
                raise ValueError("Missing primary candidate artifact: "+primary)
            if not required <= set(refs):
                hold.append("Missing required artifact IDs: " + ", ".join(sorted(required-set(refs))))
            if stage == "FINAL" and refs["deck"][0].suffix.lower() != ".pptx":
                raise ValueError("FINAL deck must be a PPTX")
            if stage == "FINAL" and video and "video" in refs and refs["video"][0].suffix.lower() != ".mp4":
                raise ValueError("Requested video must be an MP4")
            cpath = checked_ref(r.get("contract"), base)
            csha = r["contract"]["sha256"]
            d = expert.load(cpath)
            for k, expected in {"stage":stage, "mode":mode, "grade":loop["grade"],
                                "subject":loop["subject"], "profile_id":p["id"],
                                "video_requested":video}.items():
                if d.get(k) != expected:
                    raise ValueError("Contract/loop mismatch: "+k)
            if d.get("producer_actor_id") not in producers:
                raise ValueError("Contract producer not registered")
            contract_result = expert.validate(d, refs["deck"][0] if stage=="FINAL" else None)
        except (ValueError, OSError, KeyError, TypeError, AttributeError, expert.zipfile.BadZipFile, expert.ET.ParseError) as e:
            # Fail closed: do not accept finding resolutions from a missing/modified snapshot.
            reports.append({"round_id":rid,"stage":stage,"status":"HOLD","hold":[str(e)],"revise":[],
                            "open_required":[k for k,v in history.items() if v["state"]=="OPEN" and v["required"]]})
            return report(loop, reports, history, "HOLD", "Repair snapshot/reference before continuing")

        if contract_result["status"]=="HOLD":
            hold.extend("Contract: "+msg for msg in contract_result["hold"])
        if contract_result["revise"]:
            revise.extend("Contract: "+msg for msg in contract_result["revise"])

        # Each current-stage lane must be independent of every production actor.
        review_rows = {(x.get("stage"),x.get("lane")):x for x in d.get("reviews",[])}
        reviewers=set();reviewer_by_lane={}
        for ss,lane in expert.lanes(stage,video):
            x=review_rows.get((ss,lane),{})
            aid=x.get("actor_id")
            if not text(aid) or aid in producers or x.get("independence")!="INDEPENDENT":
                hold.append(f"Non-independent or missing reviewer: {ss}/{lane}")
            elif ss==stage:
                reviewers.add(aid);reviewer_by_lane[lane]=aid
        # Dossier FINAL PLAN review lanes must be carried forward exactly from accepted PLAN,
        # not replaced by new fabricated approvals.
        if stage=="FINAL" and accepted_plan:
            approved=next(x for x in reports if x["round_id"]==accepted_plan)
            plan_reviews=[x for x in d.get("reviews",[]) if x.get("stage")=="PLAN"]
            if digest(sorted(plan_reviews,key=lambda x:x.get("lane","")))!=approved.get("plan_review_sha256"):
                hold.append("FINAL PLAN review history differs from accepted PLAN snapshot")
            if plan_scope(d)!=approved.get("plan_scope_sha256"):
                hold.append("Material curriculum/core/period scope changed; require new PLAN review")

        score_maps={}
        for label, allowed in (("self_assessment",producers),("independent_assessment",reviewers)):
            card=r.get(label,{})
            if card.get("bundle_sha256")!=bundle_sha:
                hold.append(label+" bound to wrong artifact bundle")
            scores={}
            for item in card.get("items",[]):
                k=item.get("id");score=item.get("score")
                if k not in req or k in scores:
                    hold.append(label+": unexpected/duplicate criterion "+str(k));continue
                scores[k]=score
                if item.get("role")!=req[k]["role"] or item.get("actor_id") not in allowed or not text(item.get("evidence")):
                    hold.append(label+": invalid role/actor/evidence "+k)
                if label=="independent_assessment" and item.get("actor_id")!=reviewer_by_lane.get(lane_for(req[k]["role"],stage)):
                    hold.append(label+": wrong independent lane "+k)
                if type(score) is not int or not 0<=score<=4:
                    hold.append(label+": unscored/invalid criterion "+k)
                elif score==0:
                    hold.append(label+": no evidence for "+k)
                elif score<4:
                    revise.append(label+": below standard "+k)
            for k in sorted(scope-set(scores)):
                hold.append(label+": missing criterion "+k)
            score_maps[label]=scores

        # Findings cannot silently disappear or be re-created with same ID.
        for f in r.get("findings",[]):
            ident,k=f.get("id"),f.get("criterion_id")
            if not text(ident) or ident in history or k not in scope or f.get("severity") not in SEVERITIES or type(f.get("required")) is not bool:
                raise ValueError(f"{rid}: malformed/duplicate finding")
            if not all(text(f.get(x)) for x in ("location","evidence","expected","action")):
                raise ValueError(f"{rid}: finding requires location/evidence/expected/action")
            if f["severity"] in {"BLOCKER","MAJOR"} and not f["required"]:
                raise ValueError(f"{rid}: blocker/major cannot be optional")
            history[ident]={**f,"state":"OPEN","created_round":rid,"created_stage":stage,
                            "open_rounds":0,"created_bundle_sha256":bundle_sha}

        actions={}
        for a in r.get("actions",[]):
            ident=a.get("finding_id")
            old=history.get(ident)
            if ident in actions or old is None or old["state"]!="OPEN" or old["created_round"]==rid:
                raise ValueError(f"{rid}: action must refer to earlier open finding")
            if a.get("actor_id") not in producers or a.get("kind") not in {"SUBSTANTIVE","EVIDENCE_ONLY"} or not all(text(a.get(k)) for k in ("before","after","evidence")):
                raise ValueError(f"{rid}: incomplete action evidence")
            if a["kind"]=="SUBSTANTIVE":
                if bundle_sha in (previous_bundle,old["created_bundle_sha256"]) or not text(a.get("learning_ref")):
                    hold.append("Substantive revision requires new bundle and learning observation: "+ident)
            elif csha==previous_contract and bundle_sha==previous_bundle:
                hold.append("Evidence-only action must link new evidence snapshot: "+ident)
            actions[ident]=a

        invalid_snapshot=bool(hold) # do not close findings if inputs or independence are invalid
        resolved_now=set()
        for res in r.get("resolutions",[]):
            ident=res.get("finding_id");old=history.get(ident)
            if old is None or old["state"]!="OPEN" or ident in resolved_now or (old["created_round"]==rid and res.get("status")!="DEFERRED"):
                raise ValueError(f"{rid}: resolution must refer to earlier open finding (optional deferral may be immediate)")
            if old["criterion_id"] not in scope or res.get("actor_id")!=reviewer_by_lane.get(lane_for(req.get(old["criterion_id"],{}).get("role"),stage)) or res.get("actor_id") not in reviewers or res.get("bundle_sha256")!=bundle_sha or not text(res.get("evidence")):
                hold.append("Independent re-check evidence missing/wrong scope: "+str(ident));continue
            verdict=res.get("status")
            if verdict=="DEFERRED":
                if old["required"] or old["severity"] in {"BLOCKER","MAJOR"}:
                    raise ValueError(f"{rid}: mandatory finding cannot be deferred")
                if not text(res.get("reason")) or any(scores.get(old["criterion_id"])!=4 for scores in score_maps.values()):
                    hold.append("Optional deferral requires justification and scores at standard: "+ident);continue
            elif verdict=="RESOLVED":
                if ident not in actions or any(scores.get(old["criterion_id"])!=4 for scores in score_maps.values()):
                    hold.append("Closure requires documented action and both scores at standard: "+ident);continue
            else:
                raise ValueError(f"{rid}: unknown resolution status")
            if not invalid_snapshot:
                old["state"]=verdict;old["closed_round"]=rid;old["resolution"]=res
                resolved_now.add(ident)
            else:
                hold.append("Cannot close finding on invalid snapshot: "+ident)

        # Enforce linkage between every below-standard score and a required open finding.
        for k in scope:
            if any(type(scores.get(k)) is int and scores[k]<4 for scores in score_maps.values()):
                if not any(f["criterion_id"]==k and f["required"] and f["state"]=="OPEN" for f in history.values()):
                    hold.append("Below-standard criterion lacks required open finding: "+k)

        # Dossier finding IDs must agree with the loop; required issues cannot be dropped.
        contract_findings={f.get("id"):f for f in d.get("findings",[])}
        for ident,f in contract_findings.items():
            known=history.get(ident)
            if known is None or f.get("severity")!=known["severity"]:
                hold.append("Contract finding missing/conflicting in loop: "+str(ident))
            elif ((known["state"] in {"OPEN","DEFERRED"}) != (f.get("status")=="OPEN")):
                hold.append("Contract finding status disagrees with loop: "+str(ident))
        for ident,f in history.items():
            if f["state"]=="OPEN" and f["required"] and f["criterion_id"] in scope:
                revise.append("Required finding open: "+ident)
                if ident not in contract_findings:
                    hold.append("Required finding missing from round contract: "+ident)
            elif f["state"]=="OPEN" and f["criterion_id"] in scope:
                revise.append("Optional finding needs resolve or justified defer: "+ident)
        # PLAN may be revisited after a FINAL-specific issue; do not erase that issue,
        # and block final readiness until it is independently closed.
        recovery={a.get("finding_id"):a for a in r.get("recovery",[])}
        for ident,f in history.items():
            if f["state"]=="OPEN" and f["required"] and f["criterion_id"] in scope:
                f["open_rounds"]+=1
                if not f.get("recovery_documented") and f["open_rounds"]>=3:
                    detail=recovery.get(ident,{})
                    if all(text(detail.get(k)) for k in ("root_cause","alternative_strategy","evidence")):
                        f["recovery_documented"]=True
                    else:
                        hold.append("Persistent finding requires root-cause/alternative strategy: "+ident)

        halt=r.get("halt")
        if halt is not None:
            if not isinstance(halt,dict) or halt.get("kind") not in HALTS or not all(text(halt.get(k)) for k in ("reason","evidence","next_action")):
                raise ValueError(f"{rid}: malformed justified halt")
            hold.append("Explicit halt: "+halt["kind"]+" — "+halt["reason"])
        # HOLD means the evidence is incomplete/conflicting: no resolution becomes verified.
        if hold:
            for ident in resolved_now:
                history[ident]["state"]="OPEN"
                history[ident].pop("closed_round",None)
                history[ident].pop("resolution",None)
        if not hold and not revise and (path := loop.get("edrp_journal")):
            from edrp import require_gate
            targets = {ref["sha256"] for ref in r["artifacts"] if ref.get("id") in {"plan", "deck"}}
            try:
                require_gate(base, path, stage, targets, finding_ids=[
                    key for key, finding in history.items() if finding["required"]])
            except (OSError, ValueError, KeyError, TypeError) as error:
                hold.append(str(error))
        status="HOLD" if hold else "REVISE" if revise else "PASS"
        if status=="PASS" and stage=="PLAN":
            accepted_plan=rid
        reports.append({"round_id":rid,"stage":stage,"status":status,"bundle_sha256":bundle_sha,
                        "contract_sha256":csha,"plan_scope_sha256":plan_scope(d),"plan_review_sha256":digest(sorted(
                            [x for x in d.get("reviews",[]) if x.get("stage")=="PLAN"],
                            key=lambda x:x.get("lane",""))),
                        "hold":hold,"revise":revise,
                        "open_required":[k for k,v in history.items() if v["state"]=="OPEN" and v["required"]],
                        "score_counts":{k:{str(i):sum(type(v) is int and v==i for v in scores.values()) for i in range(5)} for k,scores in score_maps.items()}})
        previous=r
        previous_bundle=bundle_sha
        previous_contract=csha

    if not reports:
        return report(loop,reports,history,"HOLD","Create first PLAN round")
    last=reports[-1]
    if last["status"]=="PASS" and last["stage"]=="FINAL" and not any(f["state"]=="OPEN" for f in history.values()):
        return report(loop,reports,history,"OWNER_REVIEW_PENDING","Submit final candidate and evidence, not owner-approved")
    if last["status"]=="PASS" and last["stage"]=="PLAN":
        return report(loop,reports,history,"CONTINUE","Advance from accepted PLAN to FINAL production")
    if last["status"]=="PASS":
        return report(loop,reports,history,"REVISE","Resolve or independently defer remaining open findings")
    return report(loop,reports,history,last["status"],"Fix or resolve blocker, then append next revision; no owner-ready claim")


def report(loop, reports, history, status, action):
    return {"case_id":loop["case_id"],"status":status,"next_action":action,
            "round_reports":reports,"finding_history":history,
            "limitations":"Structural evidence and hash audit only. Does not spawn experts, establish real independence, judge graphics/teaching/playback, verify owner consent, or certify evidence truth. OWNER_REVIEW_PENDING is not Owner approval."}


def append_round(ledger_path, round_path):
    """Append a recorded candidate, retaining all previous rounds and supporting resumable HOLD."""
    ledger_path=Path(ledger_path).resolve()
    with file_lock(ledger_path.with_name(ledger_path.name+".lock")):
        loop=expert.load(ledger_path)
        loop["rounds"].append(expert.load(Path(round_path)))
        result=validate(loop,ledger_path.parent)
        # Missing/tampered primary/contract snapshots are not valid history records.
        if len(result["round_reports"])!=len(loop["rounds"]) or any("bundle_sha256" not in x for x in result["round_reports"]):
            raise ValueError("Cannot append with broken/missing snapshot; fix file references first")
        fd,temp=tempfile.mkstemp(prefix=".quality-loop-",dir=ledger_path.parent)
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as f:
                json.dump(loop,f,ensure_ascii=False,indent=2)
                f.write("\n");f.flush();os.fsync(f.fileno())
            os.replace(temp,ledger_path)
        finally:
            Path(temp).unlink(missing_ok=True)
        return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    a=sub.add_parser("template");a.add_argument("--subject",required=True);a.add_argument("--grade",type=int,required=True);a.add_argument("--video",action="store_true");a.add_argument("--mode",choices=("DEVELOP","CREATE","OPTIMIZE"),default="DEVELOP")
    a=sub.add_parser("round-template");a.add_argument("ledger",type=Path);a.add_argument("--stage",choices=("PLAN","FINAL"),required=True)
    a=sub.add_parser("fingerprint");a.add_argument("file",type=Path)
    a=sub.add_parser("bundle");a.add_argument("round",type=Path);a.add_argument("--base",type=Path,default=Path("."))
    a=sub.add_parser("append");a.add_argument("ledger",type=Path);a.add_argument("round",type=Path)
    a=sub.add_parser("validate");a.add_argument("ledger",type=Path)
    args=parser.parse_args()
    try:
        if args.command=="template":result=template(args.subject,args.grade,args.video,args.mode)
        elif args.command=="round-template":result=round_template(expert.load(args.ledger),args.stage)
        elif args.command=="fingerprint":result={"path":str(args.file),"sha256":file_sha(args.file)}
        elif args.command=="bundle":result={"bundle_sha256":artifacts(expert.load(args.round),args.base)[1]}
        elif args.command=="append":result=append_round(args.ledger,args.round)
        else:result=validate(expert.load(args.ledger),args.ledger.resolve().parent)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 1 if args.command=="validate" and result["status"]!="OWNER_REVIEW_PENDING" else 0
    except (ValueError,KeyError,TypeError,AttributeError,OSError) as e:
        print("Quality-loop audit failed: "+str(e),file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
