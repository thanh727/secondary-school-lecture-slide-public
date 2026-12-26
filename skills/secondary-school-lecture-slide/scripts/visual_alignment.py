#!/usr/bin/env python3
"""Check the evidence for a slide-image review. A reviewer still judges the pictures."""
import argparse
import json
import sys
import zipfile
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from xml.etree.ElementTree import ParseError

from pptx_inventory import inventory
from quality_loop import SHA, file_sha, text

IMAGE_FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".webp": "WEBP"}
MAX_RENDER_BYTES = 32 * 1024 * 1024
MAX_RENDER_PIXELS = 25_000_000


def check_cues(rows, slide, field, pass_value, fail_value, hold, revise):
    if not isinstance(rows, list) or (field == "required" and not rows):
        hold.append(f"Slide {slide}: {field} must identify the cues to check")
        return
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not text(row.get("cue")) or not text(row.get("observation")):
            hold.append(f"Slide {slide}: {field} needs a cue and a concrete observation")
            continue
        cue = row["cue"].strip()
        if cue in seen:
            hold.append(f"Slide {slide}: duplicate {field} cue: {cue}")
            continue
        seen.add(cue)
        result = row.get("result")
        if result == fail_value:
            revise.append(f"Slide {slide}: {cue} — {row['observation']}")
        elif result != pass_value:
            hold.append(f"Slide {slide}: unconfirmed {field} cue: {cue}")


def check_render(ref, folder):
    if not isinstance(ref, dict) or not text(ref.get("path")):
        raise ValueError("Missing render reference")
    name = Path(ref["path"])
    path = (folder / name).resolve()
    if name.is_absolute() or not path.is_relative_to(folder):
        raise ValueError("Render must be inside the review directory")
    expected_format = IMAGE_FORMATS.get(path.suffix.lower())
    if expected_format is None or not SHA.fullmatch(str(ref.get("sha256", ""))):
        raise ValueError("Render requires a supported image extension and SHA-256")
    if not path.is_file():
        raise ValueError("Missing slide render")
    with path.open("rb") as stream:
        data = stream.read(MAX_RENDER_BYTES + 1)
    if len(data) > MAX_RENDER_BYTES:
        raise ValueError("Slide render exceeds 32 MiB")
    if sha256(data).hexdigest() != ref["sha256"]:
        raise ValueError("Slide render does not match its SHA-256")

    try:
        from PIL import Image
    except ImportError as error:
        raise ValueError("Pillow is required to check slide renders") from error
    try:
        with Image.open(BytesIO(data), formats=[expected_format]) as image:
            if image.width * image.height > MAX_RENDER_PIXELS:
                raise ValueError("Slide render exceeds 25 megapixels")
            if getattr(image, "n_frames", 1) != 1:
                raise ValueError("Slide render must be a single still image")
            image.verify()
        with Image.open(BytesIO(data), formats=[expected_format]) as image:
            image.load()
    except (OSError, SyntaxError, IndexError, Image.DecompressionBombError) as error:
        raise ValueError("Unable to decode the slide render") from error
    return path


def audit(report, deck, numbers):
    """Return HOLD for missing evidence, REVISE for recorded visual failures."""
    hold, revise = [], []
    checked = set()
    folder = report.resolve().parent
    try:
        data = json.loads(report.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data["schema_version"] != 1:
            raise ValueError("Unknown illustration review format")
        if deck.suffix.lower() != ".pptx" or data.get("deck_sha256") != file_sha(deck):
            raise ValueError("Report does not match the exact PowerPoint file")
        package = inventory(deck)
        if package["missing_targets"]:
            raise ValueError("PowerPoint contains missing slide or media references")
        if not numbers or len(set(numbers)) != len(numbers) or any(
            type(number) is not int or not 1 <= number <= package["declared_slides"] for number in numbers
        ):
            raise ValueError("Select distinct slide numbers that exist in the deck")
        rows = data.get("slides")
        if not isinstance(rows, list):
            raise ValueError("Report must contain one row per selected slide")

        renders = set()
        render_owners = {}
        for row in rows:
            number = row.get("number") if isinstance(row, dict) else None
            if type(number) is not int or number not in numbers or number in checked:
                hold.append(f"Unexpected or duplicate slide: {number}")
                continue
            checked.add(number)
            if not text(row.get("anchor")):
                hold.append(f"Slide {number}: missing exact lesson, prompt or instruction anchor")
            try:
                path = check_render(row.get("render"), folder)
                if path in renders:
                    hold.append(f"Slide {number}: render file already assigned to another slide")
                renders.add(path)
                sha = row["render"]["sha256"]
                prior = render_owners.setdefault(sha, number)
                same = row.get("identical_render")
                if prior != number:
                    if not isinstance(same, dict) or same.get("slide") != prior or not text(same.get("reason")):
                        hold.append(f"Slide {number}: identical render already used for slide {prior}; explain why")
                elif same is not None:
                    hold.append(f"Slide {number}: no earlier identical render matches the reference")
            except (OSError, ValueError) as error:
                hold.append(f"Slide {number}: {error}")
            check_cues(row.get("required"), number, "required", "VISIBLE", "MISSING", hold, revise)
            check_cues(row.get("excluded"), number, "excluded", "ABSENT", "PRESENT", hold, revise)
        for number in sorted(set(numbers) - checked):
            hold.append(f"Slide {number}: review row missing")
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ParseError) as error:
        hold.append(str(error))
    status = "HOLD" if hold else "REVISE" if revise else "STRUCTURALLY_COMPLETE"
    return {"status": status, "checked_slides": sorted(checked), "hold": hold, "revise": revise}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--deck", type=Path, required=True)
    parser.add_argument("--slides", type=int, nargs="+", required=True)
    args = parser.parse_args()
    result = audit(args.report, args.deck, args.slides)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "STRUCTURALLY_COMPLETE" else 2


if __name__ == "__main__":
    sys.exit(main())
