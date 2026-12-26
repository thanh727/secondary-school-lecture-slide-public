#!/usr/bin/env python3
"""Read-only OOXML inventory. Does not render or claim playback verification."""
import argparse
import hashlib
import json
import posixpath
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"

def tag(ns, name):
    return f"{{{ns}}}{name}"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def rel_path(part):
    directory, name = posixpath.split(part)
    return posixpath.join(directory, "_rels", name + ".rels")

def target_path(part, target):
    if target.startswith("/"):
        return posixpath.normpath(target.lstrip("/"))
    return posixpath.normpath(posixpath.join(posixpath.dirname(part), target))

def inventory(path):
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        def xml(part):
            return ET.fromstring(z.read(part))
        def rels(part):
            rp = rel_path(part)
            if rp not in names:
                return {}
            return {
                item.get("Id"): {
                    "type": item.get("Type", "").rsplit("/", 1)[-1],
                    "target": (item.get("Target", "") if item.get("TargetMode") == "External"
                               else target_path(part, item.get("Target", ""))),
                    "external": item.get("TargetMode") == "External",
                }
                for item in xml(rp).findall(tag(PKG, "Relationship"))
            }
        presentation = xml("ppt/presentation.xml")
        prels = rels("ppt/presentation.xml")
        ids = presentation.find(tag(P, "sldIdLst"))
        slides, missing = [], []
        for index, item in enumerate(ids if ids is not None else [], 1):
            rid = item.get(tag(R, "id"))
            part = prels.get(rid, {}).get("target")
            if part not in names:
                missing.append({"slide": index, "target": part, "rid": rid})
                continue
            root = xml(part)
            links = rels(part)
            timing = root.find(tag(P, "timing"))
            transition = root.find(tag(P, "transition"))
            note_text = []
            assets = []
            for relation in links.values():
                target = relation["target"]
                if relation["external"]:
                    continue
                if target not in names:
                    missing.append({"slide": index, "target": target})
                    continue
                kind = relation["type"]
                if kind == "notesSlide":
                    note_text.extend(el.text or "" for el in xml(target).iter(tag(A, "t")))
                if kind in {"image", "audio", "video", "media", "oleObject", "package", "chart"}:
                    assets.append({"type": kind, "sha256": digest(z.read(target))})
            slides.append({
                "index": index,
                "part": part,
                "text": [el.text or "" for el in root.iter(tag(A, "t"))],
                "notes_text": note_text,
                "timing_sha256": digest(ET.tostring(timing)) if timing is not None else None,
                "transition_sha256": digest(ET.tostring(transition)) if transition is not None else None,
                "assets": sorted(assets, key=lambda v: (v["type"], v["sha256"])),
                "external_links": sorted((r["type"], r["target"]) for r in links.values() if r["external"]),
                "shape_ids": [el.get("id") for el in root.iter(tag(P, "cNvPr"))],
            })
        size = presentation.find(tag(P, "sldSz"))
        return {
            "file": str(path),
            "declared_slides": len(ids) if ids is not None else 0,
            "slide_size": size.attrib if size is not None else None,
            "slides": slides,
            "missing_targets": missing,
            "media": sorted(digest(z.read(n)) for n in names if n.startswith("ppt/media/") and not n.endswith("/")),
            "limitations": "Structural snapshot only; no playback, layout, scientific-content or editability verification.",
        }

def compare(original, edited):
    fields = ("text", "notes_text", "timing_sha256", "transition_sha256", "assets",
              "external_links", "shape_ids")
    differences = []
    for a, b in zip(original["slides"], edited["slides"]):
        changed = [name for name in fields if a[name] != b[name]]
        if a["index"] != b["index"]:
            changed.append("index")
        if changed:
            differences.append({"original_slide": a["index"], "edited_slide": b["index"], "fields": changed})
    return {
        "slide_count_changed": original["declared_slides"] != edited["declared_slides"],
        "size_changed": original["slide_size"] != edited["slide_size"],
        "media_hashes_changed": original["media"] != edited["media"],
        "differences": differences,
        "original_missing_targets": original["missing_targets"],
        "edited_missing_targets": edited["missing_targets"],
        "limitations": "Differences flag review, not automatic errors; unchanged fields do not prove equivalence or playback.",
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx", type=Path)
    parser.add_argument("--compare", type=Path, metavar="ORIGINAL")
    args = parser.parse_args()
    try:
        edited = inventory(args.pptx)
        result = {"inventory": edited}
        if args.compare:
            result["comparison"] = compare(inventory(args.compare), edited)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, zipfile.BadZipFile, ET.ParseError, KeyError, ValueError) as e:
        parser.exit(2, f"Inventory failed: {e}\n")

if __name__ == "__main__":
    main()
