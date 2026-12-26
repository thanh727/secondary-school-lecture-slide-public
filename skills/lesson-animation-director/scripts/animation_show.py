#!/usr/bin/env python3
"""Plan, author and inspect native PowerPoint animation. No playback certification."""
import argparse
import hashlib
import itertools
import json
import posixpath
from pathlib import Path
import re
import sys
import tempfile
import zipfile
from lxml import etree as ET

P="http://schemas.openxmlformats.org/presentationml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG="http://schemas.openxmlformats.org/package/2006/relationships"
EFFECTS={"appear":"msoAnimEffectAppear","fade":"msoAnimEffectFade","wipe":"msoAnimEffectWipe",
         "fly":"msoAnimEffectFly","zoom":"msoAnimEffectZoom","emphasize":"msoAnimEffectGrowShrink"}
TRIGGERS={"click":"msoAnimTriggerOnPageClick","with_previous":"msoAnimTriggerWithPrevious",
          "after_previous":"msoAnimTriggerAfterPrevious"}

def q(name):return f"{{{P}}}{name}"
def node(parent,name,**attr):return ET.SubElement(parent,q(name),{k:str(v) for k,v in attr.items()})
def sha(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def parse(data):
    return ET.fromstring(data,ET.XMLParser(resolve_entities=False,no_network=True,remove_blank_text=False))
def discover(z):
    root=parse(z.read("ppt/presentation.xml"))
    rel=parse(z.read("ppt/_rels/presentation.xml.rels"))
    rels={r.get("Id"):r for r in rel if r.tag==f"{{{PKG}}}Relationship"}
    slides=[]
    for i,s in enumerate(root.find(q("sldIdLst")),1):
        r=rels[s.get(f"{{{R}}}id")]
        if r.get("TargetMode")=="External" or not r.get("Type","").endswith("/slide"):
            raise ValueError("Invalid slide relationship")
        target=r.get("Target")
        part=posixpath.normpath(target.lstrip("/") if target.startswith("/") else posixpath.join("ppt",target))
        if not re.fullmatch(r"ppt/slides/[^/]+\.xml",part):raise ValueError("Unexpected slide part")
        sr=parse(z.read(part));tree=sr.find(f"{q('cSld')}/{q('spTree')}")
        if tree is None:raise ValueError("Missing slide shape tree")
        shapes={}
        for sh in tree:
            kind=ET.QName(sh).localname
            if kind not in ("sp","pic","grpSp","graphicFrame","cxnSp"):continue
            nv=next((c.find(q("cNvPr")) for c in sh if c.find(q("cNvPr")) is not None),None)
            if nv is None:continue
            ident=int(nv.get("id"))
            if ident in shapes:raise ValueError("Duplicate shape ID")
            shapes[ident]={"name":nv.get("name",""),"kind":kind,"hidden":nv.get("hidden") in ("1","true")}
        timings=list(sr.iter(q("timing")));transition=sr.find(q("transition"))
        auto=transition is not None and (transition.get("advTm") is not None or transition.get("advClick") in ("0","false"))
        slides.append({"index":i,"slide_id":int(s.get("id")),"part":part,"shapes":shapes,"has_timing":bool(timings),
          "auto_transition":auto,"slide_hidden":sr.get("show") in ("0","false"),"root":sr})
    return slides

def inspect(deck):
    with zipfile.ZipFile(deck) as z:slides=discover(z)
    report=[]
    for s in slides:
        root=s["root"];targets=[]
        for t in root.iter(q("cTn")):
            if t.get("nodeType") in ("clickEffect","withEffect","afterEffect"):
                ids=sorted({int(x.get("spid")) for x in t.iter(q("spTgt"))})
                targets.append({"node_type":t.get("nodeType"),"preset_id":t.get("presetID"),"preset_class":t.get("presetClass"),"target_shape_ids":ids})
        all_ids={int(sh.get("id")) for sh in root.iter(q("cNvPr"))}
        dangling=sorted({int(x.get("spid")) for t in root.iter(q("timing")) for x in t.iter(q("spTgt"))}-all_ids)
        report.append({**{k:v for k,v in s.items() if k!="root"},"native_effect_nodes":targets,"dangling_target_ids":dangling})
    return {"deck_sha256":sha(deck),"slides":report,"limitations":"Native timing structure only; playback, visibility, order on screen and pedagogy require PowerPoint slideshow review."}

def required(s,label):
    if not isinstance(s,str) or not s.strip():raise ValueError("Missing "+label)
def validate(deck,plan,backend):
    if Path(deck).suffix.lower()!=".pptx":raise ValueError("Only PPTX working sources supported")
    if plan.get("deck_sha256")!=sha(deck):raise ValueError("Source PPTX hash mismatch")
    with zipfile.ZipFile(deck) as z:
        if len(z.namelist())!=len(set(z.namelist())):raise ValueError("Duplicate package entries")
        if any(n.startswith("_xmlsignatures/") or n.endswith("vbaProject.bin") for n in z.namelist()):raise ValueError("Signed or macro-enabled package; use PowerPoint on a copy")
        slides=discover(z)
    entries=plan.get("slides",[])
    if [x.get("slide") for x in entries]!=list(range(1,len(slides)+1)):
        raise ValueError("Animation storyboard must cover every slide in presentation order")
    for s,p in zip(slides,entries,strict=True):
        required(p.get("purpose"),"slide purpose")
        mode=p.get("mode")
        steps=p.get("effects",[])
        if mode in ("static","preserve"):
            required(p.get("reason"),"static/preserve reason")
            if steps:raise ValueError("Static/preserve slide cannot add effects")
            if s["has_timing"] and mode=="static":raise ValueError("Existing timing requires preserve mode")
            if mode=="preserve" and not s["has_timing"]:raise ValueError("Nothing to preserve")
            continue
        if mode!="animate" or not steps:raise ValueError("Animated slide must specify effects")
        if s["has_timing"] or s["auto_transition"] or s["slide_hidden"]:
            raise ValueError("Refuse existing animation, auto-advance or hidden slide: "+str(s["index"]))
        seen=set();has_entrance=set()
        for i,e in enumerate(steps):
            ident=e.get("shape_id");effect=e.get("effect");trig=e.get("trigger")
            required(e.get("purpose"),"effect pedagogical purpose")
            if type(ident) is not int or ident not in s["shapes"] or s["shapes"][ident]["hidden"]:
                raise ValueError("Missing/hidden/non-top-level shape target")
            if effect not in EFFECTS or trig not in TRIGGERS or (i==0 and trig!="click"):raise ValueError("Unsupported effect/trigger or first effect not teacher-click")
            dur=e.get("duration_ms",1 if effect=="appear" else 450)
            delay=e.get("delay_ms",0)
            if type(dur) is not int or type(delay) is not int or not 1<=dur<=2000 or not 0<=delay<=1000:
                raise ValueError("Duration/delay out of permitted range")
            if effect=="appear" and dur!=1:raise ValueError("Appear must have 1 ms duration")
            if effect!="emphasize" and ident in has_entrance:raise ValueError("Duplicate entrance on shape")
            if effect!="emphasize":
                if ident in seen:raise ValueError("Entrance cannot follow emphasis on same target")
                has_entrance.add(ident)
            seen.add(ident)
            # Portable backend intentionally limited to reviewed simple entrance sequence.
            if backend=="native" and (effect!="appear" or trig!="click" or delay!=0):
                raise ValueError("Native XML compiler supports single teacher-click Appear only; use VBA or PowerPoint for other effects")
    return slides

def timing(steps,shapes):
    """Generate simple one-object-per-click entrances, no existing timing merged."""
    ids=itertools.count(1)
    t=ET.Element(q("timing"),nsmap={"p":P})
    def ctn(parent,**attrs):return node(parent,"cTn",id=next(ids),**attrs)
    def start(parent,delay):node(node(parent,"stCondLst"),"cond",delay=delay)
    rt=ctn(node(node(t,"tnLst"),"par"),dur="indefinite",restart="never",nodeType="tmRoot")
    seq=node(node(rt,"childTnLst"),"seq",concurrent="1",nextAc="seek")
    main=ctn(seq,dur="indefinite",nodeType="mainSeq")
    children=node(main,"childTnLst")
    for e in steps:
        outer=ctn(node(children,"par"),fill="hold");start(outer,"indefinite")
        inner=ctn(node(node(outer,"childTnLst"),"par"),fill="hold");start(inner,0)
        core=ctn(node(node(inner,"childTnLst"),"par"),presetID="1",presetClass="entr",presetSubtype="0",fill="hold",grpId="0",nodeType="clickEffect");start(core,0)
        setter=node(node(core,"childTnLst"),"set");bh=node(setter,"cBhvr")
        start(ctn(bh,dur="1",fill="hold"),0)
        node(node(bh,"tgtEl"),"spTgt",spid=e["shape_id"])
        node(node(bh,"attrNameLst"),"attrName").text="style.visibility"
        node(node(setter,"to"),"strVal",val="visible")
    for name,event in (("prevCondLst","onPrev"),("nextCondLst","onNext")):
        node(node(node(node(seq,name),"cond",evt=event,delay="0"),"tgtEl"),"sldTgt")
    # No paragraph-build definitions for whole objects; bldP is text-only in PowerPoint.
    return t

def compile_native(deck,plan,out):
    deck,out=Path(deck),Path(out);slides=validate(deck,plan,"native")
    if out.exists() or deck.resolve()==out.resolve() or out.suffix.lower()!=".pptx":raise ValueError("Use a new .pptx output")
    changed={}
    for s,p in zip(slides,plan["slides"],strict=True):
        if p["mode"]!="animate":continue
        root=s["root"];t=timing(p["effects"],s["shapes"])
        # p:timing follows transition and precedes extLst.
        ext=root.find(q("extLst"))
        if ext is None:root.append(t)
        else:root.insert(root.index(ext),t)
        changed[s["part"]]=ET.tostring(root,xml_declaration=True,encoding="UTF-8",standalone=True)
    if not changed:raise ValueError("No new animations in plan")
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        temp=Path(tmp)/"animated.pptx"
        with zipfile.ZipFile(deck) as src,zipfile.ZipFile(temp,"w") as dst:
            for info in src.infolist():dst.writestr(info,changed.get(info.filename,src.read(info.filename)))
        with zipfile.ZipFile(deck) as a,zipfile.ZipFile(temp) as b:
            if a.namelist()!=b.namelist() or b.testzip() is not None:raise ValueError("Package integrity error")
            for name in a.namelist():
                if name not in changed:
                    if a.read(name)!=b.read(name):raise ValueError("Unexpected part change")
                else:
                    prior=parse(a.read(name));new=parse(b.read(name));new.remove(new.find(q("timing")))
                    if ET.tostring(prior,method="c14n")!=ET.tostring(new,method="c14n"):
                        raise ValueError("Non-timing slide XML changed")
        report=inspect(temp)
        for p,s in zip(plan["slides"],report["slides"],strict=True):
            if p["mode"]=="animate":
                expected=[e["shape_id"] for e in p["effects"]]
                if [e["target_shape_ids"] for e in s["native_effect_nodes"]]!=[[i] for i in expected] or s["dangling_target_ids"]:
                    raise ValueError("Native timing target check failed")
        if plan["deck_sha256"]!=sha(deck):raise ValueError("Source changed")
        # Exclusive creation: never overwrite original or existing result.
        with out.open("xb") as dest, temp.open("rb") as source:
            import shutil
            shutil.copyfileobj(source,dest)
    return {"output":str(out),"source_sha256":plan["deck_sha256"],"output_sha256":sha(out),"changed_slide_parts":list(changed),"status":"STRUCTURAL_PASS_PLAYBACK_PENDING"}

def vba_string(text):
    # Emit ASCII only; names are checks, never executable strings.
    units=text.encode("utf-16-le")
    return " & ".join("ChrW("+str(int.from_bytes(units[i:i+2],"little"))+")" for i in range(0,len(units),2)) if text else '""'

def generate_vba(deck,plan,out):
    slides=validate(deck,plan,"vba")
    lines=['Attribute VB_Name = "THCS_Animation_Show"','Option Explicit','Sub ApplyTHCSAnimationShow()',
           '    Dim p As Presentation, s As Slide, sh As Shape, e As Effect',
           '    Set p = ActivePresentation',
           f'    If p.Slides.Count <> {len(slides)} Then Err.Raise 5, , "Wrong slide count"',
           f'    If StrComp(p.Name, {vba_string(Path(deck).name)}, vbTextCompare) = 0 Then Err.Raise 5, , "Rename and open a working copy, not the source"']
    active=[(s,p) for s,p in zip(slides,plan["slides"],strict=True) if p["mode"]=="animate"]
    if not active:raise ValueError("No animated slide")
    if any(len(line)>900 for line in lines):raise ValueError("Source name too long for safe VBA preflight")
    # Preflight all identities and animation states before mutation.
    for s,p in active:
        lines += [f'    Set s = p.Slides({s["index"]})',
                  f'    If s.SlideID <> {s["slide_id"]} Then Err.Raise 5, , "Wrong slide ID"',
                  '    If s.TimeLine.MainSequence.Count <> 0 Or s.TimeLine.InteractiveSequences.Count <> 0 Then Err.Raise 5, , "Existing animation"']
        for ident in sorted({e["shape_id"] for e in p["effects"]}):
            lines += [f'    Set sh = FindTHCSShape(s, {ident})']
    lines += ['    If MsgBox("Apply native animations to the OPEN WORKING COPY? Do not use the source. Discard the copy if an error occurs.", vbOKCancel) <> vbOK Then Exit Sub']
    for s,p in active:
        lines.append(f'    Set s = p.Slides({s["index"]})')
        for e in p["effects"]:
            effect,trig=e["effect"],e["trigger"]
            lines.extend([f'    Set sh = FindTHCSShape(s, {e["shape_id"]})',
               f'    Set e = s.TimeLine.MainSequence.AddEffect(Shape:=sh, effectId:={EFFECTS[effect]}, trigger:={TRIGGERS[trig]})'])
            if effect!="appear":lines.append(f'    e.Timing.Duration = {e.get("duration_ms",450)/1000:.3f}')
            lines.append(f'    e.Timing.TriggerDelayTime = {e.get("delay_ms",0)/1000:.3f}')
    lines+=['    MsgBox "Effects inserted. Save the working copy as PPTX, then verify the complete Slide Show."',
            'End Sub','Private Function FindTHCSShape(s As Slide, ident As Long) As Shape',
            '    Dim sh As Shape','    For Each sh In s.Shapes',
            '        If sh.Id = ident Then','            Set FindTHCSShape = sh','            Exit Function','        End If',
            '    Next sh','    Err.Raise 5, , "Shape ID not found"','End Function']
    out=Path(out)
    if out.suffix.lower()!=".bas":raise ValueError("Use .bas output")
    with out.open("x",encoding="ascii",newline="\r\n") as f:f.write("\n".join(lines)+"\n")
    return {"output":str(out),"sha256":sha(out),"source_sha256":plan["deck_sha256"],"status":"VBA_GENERATED_NOT_EXECUTED"}

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("inspect");a.add_argument("deck",type=Path)
    for cmd in ("compile-native","generate-vba","validate"):
        a=sub.add_parser(cmd);a.add_argument("deck",type=Path);a.add_argument("plan",type=Path)
        if cmd!="validate":a.add_argument("out",type=Path)
        else:a.add_argument("--backend",choices=("native","vba"),default="vba")
    a=p.parse_args()
    try:
        if a.cmd=="inspect":r=inspect(a.deck)
        else:
            plan=json.loads(a.plan.read_text(encoding="utf-8"))
            if a.cmd=="validate":validate(a.deck,plan,a.backend);r={"status":"STRUCTURALLY_VALID","playback":"UNVERIFIED"}
            elif a.cmd=="compile-native":r=compile_native(a.deck,plan,a.out)
            else:r=generate_vba(a.deck,plan,a.out)
        print(json.dumps(r,indent=2,ensure_ascii=False))
        return 0
    except (OSError,ValueError,KeyError,TypeError,AttributeError,zipfile.BadZipFile,ET.XMLSyntaxError) as exc:
        print(f"Animation failed: {exc}",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
