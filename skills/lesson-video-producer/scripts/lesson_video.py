#!/usr/bin/env python3
"""Produce local narrated slide video using vendored APS media primitives."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import sys
import tempfile
import wave

import narrated_media as media

def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def resolve(base,record):
    if not isinstance(record,dict) or not isinstance(record.get("path"),str) or Path(record["path"]).is_absolute():
        raise ValueError("Input must be a relative file path")
    p=(base/record["path"]).resolve()
    if not p.is_relative_to(base.resolve()) or not p.is_file():raise ValueError("Input missing or outside manifest directory")
    if not re.fullmatch("[0-9a-f]{64}",str(record.get("sha256",""))) or digest(p)!=record["sha256"]:
        raise ValueError(f"Input hash mismatch: {record['path']}")
    return p

def load_spec(spec):
    base=spec.resolve().parent
    d=json.loads(spec.read_text(encoding="utf-8"))
    deck=resolve(base,d["deck"])
    if deck.suffix.lower()!=".pptx":raise ValueError("Expected PPTX source")
    script=resolve(base,d["approved_script"])
    approval=json.loads(script.read_text(encoding="utf-8"))
    if approval.get("status")!="APPROVED" or approval.get("deck_sha256")!=d["deck"]["sha256"] or not str(approval.get("approval_evidence","")).strip():
        raise ValueError("Script approval/deck binding missing")
    segments=approval["segments"]
    if not segments or len(segments)!=len(d["segments"]):raise ValueError("Script/media segment count differs")
    if d.get("language","vie") not in ("vie","eng"):raise ValueError("Language must be vie or eng")
    planned=[]
    last=0
    for s,m in zip(segments,d["segments"],strict=True):
        slide=s["slide"];text=s["text"]
        if type(slide) is not int or slide<last or slide<1 or not isinstance(text,str) or not text.strip() or "\n" in text or len(text)>160:
            raise ValueError("Invalid ordered segment/short caption")
        if m["slide"]!=slide or m["text"]!=text:raise ValueError("Media segment differs from approved script")
        if list(m.get("overlays",[]))!=list(s.get("overlays",[])):raise ValueError("Overlay differs from approved script")
        image=resolve(base,m["image"]);audio=resolve(base,m["audio"])
        if image.suffix.lower() not in (".png",".jpg",".jpeg") or audio.suffix.lower() not in (".wav",".m4a",".mp3",".flac"):raise ValueError("Unsupported slide image or audio format")
        for o in m.get("overlays",[]):
            if o.get("kind") not in ("highlight","pointer") or set(o)-{"kind","rect","shape","color"}:raise ValueError("Only static approved pointer/highlight allowed")
            r=o.get("rect",[])
            if len(r)!=4 or any(not isinstance(x,(float,int)) or not math.isfinite(x) for x in r) or min(r)<0 or r[2]<=0 or r[3]<=0 or r[0]+r[2]>1 or r[1]+r[3]>1:raise ValueError("Overlay must fit normalized source bounds")
        planned.append((s,m,image,audio))
        last=slide
    return d,planned

def review_gate(workspace, journal, stage, sha256):
    # Import only the bundled Lecture supervisor protocol; this does not load an optional plugin.
    tools = Path(__file__).resolve().parents[2] / "secondary-school-lecture-slide" / "scripts"
    sys.path.insert(0, str(tools))
    try:
        from edrp import require_gate
        require_gate(workspace, journal, stage, sha256)
    finally:
        sys.path.pop(0)


def release_check(out, workspace, journal):
    technical = verify(out)
    movie = Path(out) / "Narrated-Presentation.mp4"
    review_gate(workspace, journal, "FINAL", digest(movie))
    return technical | {"status":"OWNER_REVIEW_PENDING", "video_sha256":digest(movie),
                        "owner_approval":"required", "release_authorized":False}


def produce(spec,out):
    spec=Path(spec);out=Path(out)
    d,segments=load_spec(spec)
    if review := d.get("lecture_review"):
        review_gate(spec.resolve().parent, review["journal"], "PLAN", d["approved_script"]["sha256"])
    if out.exists():raise ValueError("Output already exists")
    out.parent.mkdir(parents=True,exist_ok=True)
    original_spec_hash=digest(spec)
    with tempfile.TemporaryDirectory(dir=out.parent,prefix=".lesson-video-") as tmp:
        scratch=Path(tmp)/"scratch";scratch.mkdir()
        stage=Path(tmp)/"delivery";stage.mkdir()
        frames=0;captions=[];timeline=[];clips=[]
        with wave.open(str(scratch/"narration.wav"),"wb") as wav:
            wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(media.SAMPLE_RATE)
            for i,(s,m,image,audio) in enumerate(segments):
                data,samples=media.pcm(audio,scratch)
                if samples<=0:raise ValueError("Empty audio")
                count=(samples+media.SAMPLES_PER_FRAME-1)//media.SAMPLES_PER_FRAME
                wav.writeframesraw(data)
                wav.writeframesraw(bytes((count*media.SAMPLES_PER_FRAME-samples)*2))
                state=scratch/f"image-{i:05}.png"
                media.paint(image,m.get("overlays",[]),state)
                clip=scratch/f"clip-{i:05}.mp4"
                media.encode_visual(state,count,clip)
                clips.append(clip.name)
                captions.append({"start_frame":frames,"end_frame":frames+count,"text":s["text"]})
                timeline.append({"slide":s["slide"],"start_frame":frames,"end_frame":frames+count,"speech_samples":samples,"image_sha256":m["image"]["sha256"],"audio_sha256":m["audio"]["sha256"]})
                frames+=count
        (scratch/"clips.txt").write_text("".join(f"file '{c}'\n" for c in clips),encoding="utf-8")
        (stage/"Captions.srt").write_text(media.captions(captions),encoding="utf-8")
        report={"mode":"video","visual_mode":"static_render_and_optional_static_highlight","total_frames":frames,"fps":media.FPS,"captions":captions,"timeline":timeline,"deck_sha256":d["deck"]["sha256"],"script_sha256":d["approved_script"]["sha256"],"spec_sha256":original_spec_hash,"audio_mode":"locally supplied recordings","review":"HOLD_PENDING_INDEPENDENT_LISTENING_AND_VISUAL_REVIEW"}
        media.encode_outputs(scratch,stage,d.get("language","vie"),True)
        media.verify_streams(stage,report)
        if digest(spec)!=original_spec_hash:raise ValueError("Manifest changed during production")
        load_spec(spec) # recheck source hashes before publishing
        report["media_verification"]="PASS"
        report["outputs"]={p.name:digest(p) for p in stage.iterdir() if p.is_file()}
        (stage/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        stage.rename(out)
    return report

def verify(out):
    out=Path(out)
    report=json.loads((out/"report.json").read_text(encoding="utf-8"))
    if set(report["outputs"])!={"Captions.srt","Narration.m4a","Narrated-Presentation.mp4"}:raise ValueError("Incomplete output manifest")
    for name,sha in report["outputs"].items():
        if digest(out/name)!=sha:raise ValueError("Modified output "+name)
    media.verify_streams(out,report)
    return {"status":"TECHNICAL_PASS","review":report["review"],"total_frames":report["total_frames"]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("produce");a.add_argument("spec",type=Path);a.add_argument("out",type=Path)
    a=sub.add_parser("verify");a.add_argument("out",type=Path)
    a=sub.add_parser("release-check")
    a.add_argument("out",type=Path)
    a.add_argument("--workspace",type=Path,required=True)
    a.add_argument("--journal",default="edrp-journal.json")
    a=p.parse_args()
    try:
        if a.cmd=="produce": result=produce(a.spec,a.out)
        elif a.cmd=="verify": result=verify(a.out)
        else: result=release_check(a.out,a.workspace,a.journal)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except Exception as e:
        print(f"Video production failed: {e}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
