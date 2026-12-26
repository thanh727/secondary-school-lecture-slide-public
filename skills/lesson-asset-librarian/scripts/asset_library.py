#!/usr/bin/env python3
"""Local persistent, permission-scoped, content-addressed classroom assets."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
import uuid

DEFAULT = Path(os.environ.get("THCS_ASSET_HOME", Path.home()/".local/share/secondary-school-lecture-slide/assets"))
TYPES = ("icon","decor","illustration","diagram","formula","chart","template","character","video-element")
EXTENSIONS = {".svg",".png",".jpg",".jpeg",".webp",".gif",".pptx",".potx",".pdf",".mp4",".webm"}

def hash_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def required(value):
    if not isinstance(value,str) or not value.strip():
        raise ValueError("Required metadata missing")
    return value.strip()

def selector(scope, key):
    if scope not in ("global","subject","profile"):
        raise ValueError("Invalid scope")
    key=key.strip().casefold()
    if (scope=="global") != (not key):
        raise ValueError("Subject/profile must have selector; global must not")
    return key

class Library:
    def __init__(self, root=DEFAULT):
        self.root=Path(root).expanduser()
        self.root.mkdir(mode=0o700,parents=True,exist_ok=True)
        (self.root/"blobs").mkdir(mode=0o700,exist_ok=True)
        self.db=sqlite3.connect(self.root/"catalog.sqlite3")
        self.db.row_factory=sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS asset(
            id TEXT PRIMARY KEY, sha256 TEXT NOT NULL, ext TEXT NOT NULL,
            title TEXT NOT NULL, kind TEXT NOT NULL, tags TEXT NOT NULL,
            style TEXT NOT NULL, scope TEXT NOT NULL, selector TEXT NOT NULL,
            provenance TEXT NOT NULL, rights TEXT NOT NULL, editable TEXT NOT NULL,
            parent TEXT REFERENCES asset(id), created TEXT NOT NULL,
            state TEXT NOT NULL, approval TEXT NOT NULL DEFAULT '',
            UNIQUE(sha256,scope,selector,ext)
        );
        CREATE TABLE IF NOT EXISTS event(
            id INTEGER PRIMARY KEY, asset_id TEXT NOT NULL REFERENCES asset(id),
            action TEXT NOT NULL, actor TEXT NOT NULL, evidence TEXT NOT NULL,
            lesson TEXT NOT NULL DEFAULT '', created TEXT NOT NULL
        );""")

    def close(self):
        self.db.close()

    @staticmethod
    def visible(a, subject="", profile=""):
        return a["scope"]=="global" or (a["scope"]=="subject" and a["selector"]==subject.strip().casefold()) or (a["scope"]=="profile" and a["selector"]==profile.strip().casefold())

    def row(self, ident):
        a=self.db.execute("SELECT * FROM asset WHERE id=?",(ident,)).fetchone()
        if not a: raise ValueError("Unknown asset")
        return dict(a)

    def blob(self,a):
        p=self.root/"blobs"/(a["sha256"]+a["ext"])
        if not p.is_file() or hash_file(p)!=a["sha256"]: raise ValueError("Asset blob missing or modified")
        return p

    def event(self,ident,action,actor,evidence,lesson=""):
        self.db.execute("INSERT INTO event(asset_id,action,actor,evidence,lesson,created) VALUES(?,?,?,?,?,?)",
                        (ident,action,required(actor),required(evidence),lesson,now()))

    def add(self, source, *, title, kind, tags, style, scope="global", key="", provenance, rights, editable, actor, parent=None):
        source=Path(source)
        key=selector(scope,key)
        ext=source.suffix.lower()
        if kind not in TYPES or ext not in EXTENSIONS or not source.is_file():
            raise ValueError("Unsupported asset kind/format or missing file")
        title, tags, style, provenance, rights, editable, actor=map(required,(title,tags,style,provenance,rights,editable,actor))
        digest=hash_file(source)
        if parent:
            p=self.row(parent)
            self.blob(p)
            if p["scope"]!="global" and (p["scope"],p["selector"])!=(scope,key):
                raise ValueError("Cannot change restricted parent scope")
        with self.db:
            existing=self.db.execute("SELECT * FROM asset WHERE sha256=? AND scope=? AND selector=? AND ext=?",(digest,scope,key,ext)).fetchone()
            if existing:
                self.blob(existing)
                return {"id":existing["id"],"duplicate":True,"state":existing["state"]}
            # A byte-identical restricted asset cannot enter a different scope through re-registration.
            for prior in self.db.execute("SELECT * FROM asset WHERE sha256=?",(digest,)):
                if prior["scope"]!="global" and (prior["scope"],prior["selector"])!=(scope,key):
                    raise ValueError("Identical restricted asset exists in another scope")
            p=self.root/"blobs"/(digest+ext)
            if not p.exists():
                fd,tmp=tempfile.mkstemp(dir=p.parent)
                os.close(fd)
                try:
                    shutil.copyfile(source,tmp)
                    if hash_file(Path(tmp))!=digest:raise ValueError("Source changed during import")
                    os.replace(tmp,p)
                finally:
                    Path(tmp).unlink(missing_ok=True)
            if hash_file(p)!=digest:raise ValueError("Existing blob integrity error")
            ident=uuid.uuid4().hex
            self.db.execute("INSERT INTO asset VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
              (ident,digest,ext,title,kind,tags,style,scope,key,provenance,rights,editable,parent,now(),"CANDIDATE",""))
            self.event(ident,"ADD",actor,provenance)
        return {"id":ident,"duplicate":False,"state":"CANDIDATE"}

    def search(self,query="",subject="",profile="",kind=None,include_candidates=False):
        results=[]
        terms=query.casefold().split()
        for a in self.db.execute("SELECT * FROM asset ORDER BY title,id"):
            if not self.visible(a,subject,profile):continue
            if a["state"] not in (("APPROVED","CANDIDATE") if include_candidates else ("APPROVED",)):continue
            if kind and a["kind"]!=kind:continue
            hay=" ".join(a[k] for k in ("title","tags","style","kind")).casefold()
            if all(t in hay for t in terms):results.append(dict(a))
        return results

    def transition(self,ident,state,actor,evidence):
        with self.db:
            a=self.row(ident)
            if (a["state"],state) not in (("CANDIDATE","APPROVED"),("CANDIDATE","RETIRED"),("APPROVED","RETIRED")):
                raise ValueError("Invalid state transition")
            self.blob(a)
            self.event(ident,state,actor,evidence)
            self.db.execute("UPDATE asset SET state=?,approval=? WHERE id=?",(state,required(evidence),ident))
        return self.row(ident)

    def reuse(self,ident,dest,*,lesson,actor,subject="",profile=""):
        dest=Path(dest)
        lesson,actor=required(lesson),required(actor)
        with self.db:
            a=self.row(ident)
            if a["state"]!="APPROVED" or not self.visible(a,subject,profile):
                raise ValueError("Asset not approved or outside scope")
            p=self.blob(a)
            if dest.suffix.lower()!=a["ext"]:raise ValueError("Keep original format")
            dest.parent.mkdir(parents=True,exist_ok=True)
            # Exclusive destination creation; no overwrite.
            try:
                with dest.open("xb") as out, p.open("rb") as src:shutil.copyfileobj(src,out)
            except FileExistsError:raise
            try:
                if hash_file(dest)!=a["sha256"]:raise ValueError("Export integrity error")
                self.event(ident,"REUSE",actor,a["sha256"],lesson)
            except Exception:
                dest.unlink(missing_ok=True);raise
        return {"id":ident,"sha256":a["sha256"],"lesson":lesson,"path":str(dest)}

    def usage(self,ident,subject="",profile=""):
        a=self.row(ident)
        if not self.visible(a,subject,profile):raise ValueError("Outside scope")
        return [dict(r) for r in self.db.execute("SELECT * FROM event WHERE asset_id=? AND action='REUSE' ORDER BY id",(ident,))]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=DEFAULT)
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("add");a.add_argument("source",type=Path)
    for key in ("title","tags","style","provenance","rights","editable","actor"):a.add_argument("--"+key,required=True)
    a.add_argument("--kind",choices=TYPES,required=True);a.add_argument("--scope",choices=("global","subject","profile"),default="global");a.add_argument("--key",default="");a.add_argument("--parent")
    a=sub.add_parser("search");a.add_argument("query",nargs="?",default="");a.add_argument("--kind",choices=TYPES);a.add_argument("--include-candidates",action="store_true")
    for cmd in ("approve","retire"):
        a=sub.add_parser(cmd);a.add_argument("id");a.add_argument("--actor",required=True);a.add_argument("--evidence",required=True)
    a=sub.add_parser("reuse");a.add_argument("id");a.add_argument("dest",type=Path);a.add_argument("--lesson",required=True);a.add_argument("--actor",required=True)
    a=sub.add_parser("usage");a.add_argument("id")
    for cmd in ("search","reuse","usage"):
        sub.choices[cmd].add_argument("--subject",default="");sub.choices[cmd].add_argument("--profile",default="")
    a=sub.add_parser("seed");a.add_argument("--actor",required=True)
    args=vars(p.parse_args());cmd=args.pop("cmd");lib=Library(args.pop("root"))
    try:
        if cmd=="add":result=lib.add(**args)
        elif cmd=="search":result=lib.search(**args)
        elif cmd in ("approve","retire"):result=lib.transition(args["id"],"APPROVED" if cmd=="approve" else "RETIRED",args["actor"],args["evidence"])
        elif cmd=="reuse":result=lib.reuse(args.pop("id"),**args)
        elif cmd=="usage":result=lib.usage(args.pop("id"),**args)
        else:
            result=[lib.add(f,title=f.stem,kind="icon",tags="classroom activity "+f.stem,style="rounded pastel",provenance="Original plugin starter shapes v0.4.0",rights="Owner review before classroom reuse",editable="Editable SVG vector",actor=args["actor"]) for f in sorted((Path(__file__).resolve().parents[1]/"starter").glob("*.svg"))]
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,OSError,sqlite3.Error) as exc:
        print(f"Asset library: {exc}",file=sys.stderr);return 2
    finally:lib.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
