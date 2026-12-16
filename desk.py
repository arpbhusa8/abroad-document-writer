# /// script
# requires-python = ">=3.11"
# dependencies = ["python-docx==1.2.0","pypdfium2>=4.30,<6","Pillow>=11,<14","playwright>=1.50,<2"]
# ///
"""Case preparation, review and controlled Word export for the SOP desk."""

import argparse
import hashlib
import json
import os
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

from tools.pages import capture
from tools.editing import audit, snapshot, suggest
from tools.filing import homes, file_pack, component
from tools.read_files import inputs, read, excerpts
from tools.routes import (
    COUNTRIES,
    FIELDS,
    FLAGS,
    KINDS,
    country,
    plan,
    preflight,
    preparation_gaps,
    resolve,
    review_rules,
)

BASE = Path(__file__).resolve().parent
TOPICS = [
    "Current circumstances",
    "Choice of course, provider and Australia",
    "Benefits of completing the course",
    "Other relevant information",
]
CHECKS = [
    "prompt_and_assistance_rules",
    "originals_and_translations",
    "chronology_and_history",
    "funds_and_arithmetic",
    "public_sources",
    "voice_and_facts",
]
BAD = re.compile(
    r"\*{2,}|_{3,}|\[.+?\]|\{.+?\}|\b(?:TBD|TODO|XXX+|insert here|as an AI|sure, here|a factual note|supporting links|as per my information|word count|let me know if)\b|https?://|\b[\w.+-]+@[\w.-]+\.\w+",
    re.IGNORECASE,
)
NUM = re.compile(r"(?<!\w)\d+(?:,\d{2,3})*(?:\.\d+)?%?")
STYLE = [
    "strong sense of belonging",
    "my strongest ties are in nepal",
    "actively involved in community and cultural activities",
    "world-class",
    "aligns perfectly",
    "recover my study investment",
    "unwavering",
    "pivotal",
    "—",
]


def section(label=""):
    return {
        "heading": label,
        "answer": "",
        "sources": [],
        "max_words": None,
        "min_chars": None,
        "max_chars": None,
    }


def new(folder, kind, destination="", also=(), flags=(), client=None, *, auto=False):
    if client is not None:
        component(client)
    kinds = [kind, *also]
    destination = destination or (
        "Australia" if "gs" in kinds
        else "United Kingdom" if "ucas" in kinds
        else "United States" if "commonapp" in kinds
        else ""
    )
    code = country(destination)
    destination = COUNTRIES.get(code, (destination,))[0]

    def blank(k):
        headings = TOPICS if k == "gs" else [""] * (3 if k == "ucas" else 1)
        return {
            "kind": k,
            "title": {"gs": "Genuine Student", "commonapp": "Common App Personal Essay"}.get(k, ""),
            "max_words": None,
            "max_chars": None,
            "parts": [section(t) for t in headings],
        }

    resolve(
        {
            "destination": destination,
            "documents": [blank(k) for k in kinds],
            "flags": list(flags),
        }
    )

    folder.mkdir(parents=True, exist_ok=False)
    (folder / "input").mkdir()
    (folder / "public").mkdir()
    obj = {
        "destination": destination,
        "flags": list(flags),
        "brief": "",
        "assistance": "",
        "extra_gs": None,
        "sums": [],
        "issues": [],
        "checks": {k: False for k in CHECKS},
        "sources": {},
        "documents": [blank(k) for k in kinds],
    }
    if auto:
        obj["auto"] = True
    (folder / "case.json").write_text(json.dumps(obj, indent=2))
    (folder / "intake.md").write_text((BASE / "Guide" / "intake.md").read_text())
    if client:
        homes(folder, obj, client)
    print("Created", folder)
    plan(folder, obj)


def numbers(s):
    return {n.replace(",", "") for n in NUM.findall(s)}


def check_limit(label, text, spec, errors, cap=None):
    for field, value in [
        ("min_words", len(text.split())),
        ("max_words", len(text.split())),
        ("min_chars", len(text)),
        ("max_chars", len(text)),
    ]:
        limit = spec.get(field)
        if field == "max_words" and cap:
            limit = min(limit, cap) if limit is not None else cap
        if limit is not None and (
            type(limit) != int
            or limit < 1
            or (value < limit if field.startswith("min") else value > limit)
        ):
            errors.append(f"{label} {field} {limit}, got {value}.")


def validate(c, folder):
    errors = review_rules(c)
    notes = []
    counts = []
    ledger = []
    seen = set()
    if not c["destination"].strip() or not c["brief"].strip():
        errors.append("Record destination, prompt source and recipient.")
    if c["assistance"] not in ("editing permitted", "student original"):
        errors.append(
            "Resolve authorship and permitted help. Use feedback only until resolved."
        )
    for k in CHECKS:
        if c["checks"].get(k) is not True:
            errors.append("Check " + k)
    errors.extend("Open issue: " + t for t in c["issues"])
    from decimal import Decimal, InvalidOperation

    for item in c.get("sums", []):
        try:
            amounts = []
            for ref, value in item["items"]:
                value = str(value).replace(",", "")
                src = c["sources"][ref]
                if src.get("checked") is not True or value not in numbers(src["fact"]):
                    errors.append("Unverified component in " + item["label"])
                amounts.append(Decimal(value))
            total = sum(amounts)
            if not amounts or total != Decimal(str(item["total"]).replace(",", "")):
                errors.append(f"{item['label']} recalculates to {total}, check total.")
            ledger.append(f"{item['label']} = {total}")
        except (KeyError, ValueError, InvalidOperation):
            errors.append("Incomplete arithmetic check.")
    if not c["documents"]:
        errors.append("No output requested.")
    for i, d in enumerate(c["documents"], 1):
        gs = d["kind"] == "gs"
        if d["kind"] not in KINDS:
            errors.append("Unknown route.")
        if not d["title"].strip() or not d["parts"]:
            errors.append(f"D{i} needs a title and text.")
        if BAD.search(d["title"]):
            errors.append(f"D{i} check title.")
        if gs and (
            c["destination"] != "Australia"
            or type(c["extra_gs"]) != bool
            or len(d["parts"]) != 4 + int(c["extra_gs"])
        ):
            errors.append(
                "Confirm Australian GS route, conditional question and complete part count."
            )
        alltext = []
        for j, p in enumerate(d["parts"], 1):
            key = f"D{i}.{j}"
            t = p["answer"].strip()
            if d["kind"] in FIELDS and not p["heading"].strip():
                errors.append(key + " missing question.")
            if (
                not t
                or BAD.search(t)
                or re.search(r"\*{2,}|_{3,}|\b(?:TBD|TODO)\b", p["heading"])
            ):
                errors.append(
                    key + " empty, unfinished, contact details or editorial text."
                )
            if not p["sources"]:
                errors.append(key + " missing source references.")
            check_limit(key, t, p, errors, 150 if gs else None)
            counts.append(f"{key}  {len(t.split())} words / {len(t)} characters")
            if gs and len(t.split()) > 145:
                notes.append(key + " check portal counter and trim if needed.")
            alltext.append(t)
            for para in t.split("\n"):
                if len(para.split()) < 10:
                    continue
                norm = " ".join(para.lower().split())
                if norm in seen:
                    notes.append(key + " repeated paragraph. Check for copy over.")
                seen.add(norm)
            for phrase in STYLE:
                if phrase in t.lower():
                    notes.append(key + " review wording: " + phrase)
            support = []
            for sid in dict.fromkeys(p["sources"]):
                source = c["sources"].get(sid)
                if (
                    not source
                    or not source.get("fact", "").strip()
                    or source.get("checked") is not True
                ):
                    errors.append(f"{key} verify {sid}.")
                    continue
                typ = source["type"]
                loc = source["where"]
                if typ not in ("record", "interview", "public") or not loc.strip():
                    errors.append(f"{key} incomplete reference {sid}.")
                if typ == "record" and loc.partition("#")[0] not in dict(
                    inputs_cached(folder)
                ):
                    errors.append(f"{key} source file not in input: {sid}.")
                if typ == "public":
                    url = urlsplit(loc)
                    if (
                        url.scheme not in ("http", "https")
                        or not url.hostname
                        or url.username
                        or re.search(r"\s", loc)
                    ):
                        errors.append(f"{key} check public URL {sid}.")
                    try:
                        if date.fromisoformat(source["date"]) > date.today():
                            raise ValueError("Future check")
                    except (KeyError, TypeError, ValueError):
                        errors.append(f"{key} check source date {sid}.")
                    if source.get("image"):
                        pic = folder / "public" / source["image"]
                        if (
                            pic.parent.resolve() != (folder / "public").resolve()
                            or pic.is_symlink()
                            or not pic.is_file()
                            or pic.suffix.lower() not in (".png", ".jpg", ".jpeg")
                        ):
                            errors.append(key + " invalid public screenshot.")
                support.append(source["fact"])
                ledger.append(f"{key} [{sid}] {typ} | {loc} | {source['fact']}")
            extra = numbers(t) - numbers(" ".join(support))
            if extra:
                errors.append(
                    key
                    + " numbers absent from cited facts: "
                    + ", ".join(sorted(extra))
                )
        joined = "\n\n".join(alltext)
        check_limit("D" + str(i), joined, d, errors)
        counts.append(
            f"D{i} body total  {len(joined.split())} words / {len(joined)} characters"
        )
    return errors, notes, counts, ledger


from functools import lru_cache


@lru_cache
def inputs_cached(folder):
    return tuple(inputs(folder))


def paper(title, status):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(23)
    sec.top_margin = sec.bottom_margin = Mm(22)
    normal = doc.styles["Normal"]
    normal.font.name = "Cambria"
    normal.font.size = Pt(11.5)
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.line_spacing = 1.13
    normal.paragraph_format.widow_control = True
    for style, size, col in [("Title", 20, "18364B"), ("Heading 1", 12, "116762")]:
        h = doc.styles[style]
        h.font.name = "Calibri"
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = RGBColor.from_string(col)
        h.paragraph_format.keep_with_next = True
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(4)
    if status:
        run = sec.header.paragraphs[0].add_run(status)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor.from_string("A24117")
    foot = sec.footer.paragraphs[0]
    foot.alignment = 2
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    foot._p.append(field)
    doc.add_heading(title, 0)
    return doc


def link(p, url):
    target = OxmlElement("w:hyperlink")
    target.set(qn("r:id"), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
    r = p.add_run(url)
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor.from_string("165A89")
    r.underline = True
    target.append(r._r)
    p._p.append(target)


def export(c, folder, out, status):
    refs = {}
    for i, d in enumerate(c["documents"], 1):
        doc = paper(d["title"], status)
        text = []
        for j, p in enumerate(d["parts"], 1):
            if p["heading"]:
                doc.add_heading(p["heading"], 1)
            for para in p["answer"].strip().splitlines():
                if para.strip():
                    doc.add_paragraph(para.strip())
            text.append(p["answer"].strip())
            for sid in p["sources"]:
                s = c["sources"][sid]
                if s["type"] != "public":
                    continue
                canonical = s["where"].strip().rstrip("/")
                entry = refs.setdefault(canonical, {"source": s, "claims": {}})
                use = f"{d['title']} · {p['heading'] or 'paragraph ' + str(j)}"
                uses = entry["claims"].setdefault(s["fact"], [])
                if use not in uses:
                    uses.append(use)
        stem = str(i) + "-" + d["kind"]
        doc.save(out / (stem + ".docx"))
        if not status and d["kind"] in FIELDS | {"commonapp"}:
            for j, t in enumerate(text, 1):
                (out / f"{stem}-{j}.txt").write_text(t)
    if refs:
        doc = paper("Supporting links", status)
        for n, entry in enumerate(refs.values(), 1):
            s = entry["source"]
            doc.add_heading(f"Source {n}    /    Checked {s['date']}", 1)
            for fact, uses in entry["claims"].items():
                doc.add_paragraph(fact)
                for use in uses:
                    r = doc.add_paragraph().add_run(use)
                    r.font.size = Pt(10)
                    r.font.color.rgb = RGBColor.from_string("455962")
            link(doc.add_paragraph(), s["where"])
            if s.get("image"):
                shape = doc.add_picture(
                    str(folder / "public" / s["image"]), width=Mm(150)
                )
                if shape.height > Mm(180):
                    shape.width = int(shape.width * Mm(180) / shape.height)
                    shape.height = Mm(180)
        doc.save(out / "Supporting links.docx")


def review(folder, release=None, finish=False):
    inputs_cached.cache_clear()
    c = json.loads((folder / "case.json").read_text())
    plan(folder, c)
    manifest = dict(inputs_cached(folder))
    errors, notes, counts, ledger = validate(c, folder)
    errors.extend(audit(folder, c))
    if folder.name != "DEMO" and any(
        "Fictional training notes" in str(s) or "Training profile." in str(s)
        for s in c["sources"].values()
    ):
        errors.append(
            "Example prose detected. Remove it and use the student’s own account."
        )
    if not manifest:
        errors.append("Add case material to input.")
    index = folder / "working/index.json"
    if not index.exists() or json.loads(index.read_text()) != manifest:
        errors.append("Input changed. Run read and recheck sources.")
    digest = hashlib.sha256(
        json.dumps(
            [folder.name, c, manifest], sort_keys=True, ensure_ascii=False
        ).encode()
    )
    for source in c["sources"].values():
        if source.get("type") == "public" and source.get("image") and not errors:
            digest.update((folder / "public" / source["image"]).read_bytes())
    rev = digest.hexdigest()[:16]
    summary = [
        "PRIVATE REVIEW   " + rev,
        *counts,
        "",
        "BLOCKERS",
        *(errors or ["None recorded"]),
        "",
        "EDITOR REVIEW",
        *notes,
        "",
        "SOURCE MAP",
        *ledger,
    ]
    (folder / "QA.txt").write_text("\n".join(summary))
    print(f"Revision {rev} | {len(errors)} blockers, {len(notes)} notes. See QA.txt.")
    if errors:
        print("\n".join(errors[:5]))
    if errors:
        raise SystemExit(1)
    if release:
        prev = folder / "review" / rev
        if (
            release != rev
            or not (prev / "reviewed-input.txt").is_file()
            or folder.name == "DEMO"
        ):
            raise ValueError(
                "Review the current revision first. Demo cases cannot be released."
            )
        out = folder / "delivery" / rev
        status = ""
    else:
        out = folder / "review" / rev
        status = (
            "FICTIONAL EXAMPLE    /    DO NOT SUBMIT"
            if folder.name == "DEMO"
            else "DRAFT FOR REVIEW    /    " + rev
        )
    out.mkdir(exist_ok=not release, parents=True)
    export(c, folder, out, status)
    file_pack(folder, c, out, bool(release))
    if not release:
        (out / "reviewed-input.txt").write_text(rev)
    print(out)
    if finish and not release:
        ready = folder / "final" / rev
        ready.mkdir(exist_ok=True, parents=True)
        export(c, folder, ready, status if folder.name == "DEMO" else "")
        file_pack(folder, c, ready, True, ready=True)
        print("Final files for approval:", ready)
    return rev


def auto_mode(folder, enabled=True):
    path = folder / "case.json"
    if path.is_symlink():
        raise ValueError("Use a local case file.")
    c = json.loads(path.read_text())
    preflight([d["kind"] for d in c["documents"]], c["destination"])
    resolve(c)
    if (c.get("auto") is True) != enabled:
        if enabled:
            c["auto"] = True
        else:
            c.pop("auto", None)
        temp = folder / "case.json.auto.tmp"
        with temp.open("x") as f:
            json.dump(c, f, ensure_ascii=False, indent=2)
        temp.replace(path)
    if enabled:
        read(folder)
        # Changed inputs invalidate the checks and source confirmations on disk.
        c = json.loads(path.read_text())
        if (
            c["documents"]
            and all(c["checks"].get(k) is True for k in CHECKS)
            and not c["issues"]
            and not preparation_gaps(c)
            and all(
                d["parts"] and all(p["answer"].strip() for p in d["parts"])
                for d in c["documents"]
            )
        ):
            return review(folder, finish=True)
    plan(folder, c)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workspace",
        type=Path,
        default=BASE,
        help="Private data directory for installed plugin users",
    )
    sub = parser.add_subparsers(dest="action", required=True)
    for op in [
        "new",
        "auto",
        "organize",
        "read",
        "find",
        "pages",
        "before-edit",
        "suggest",
        "route",
        "review",
        "final",
        "release",
    ]:
        cmd = sub.add_parser(op)
        cmd.add_argument("case")
        if op == "find":
            cmd.add_argument("query")
            cmd.add_argument("--limit", type=int, default=1200)
        if op == "route":
            cmd.add_argument("--full", action="store_true")
        if op == "pages":
            cmd.add_argument("file")
            choose = cmd.add_mutually_exclusive_group()
            choose.add_argument("--pages", type=int, nargs="+")
            choose.add_argument("--match")
            cmd.add_argument(
                "--region",
                type=int,
                nargs=4,
                metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"),
            )
        if op in ("new", "organize"):
            cmd.add_argument("--client")
        if op == "auto":
            cmd.add_argument("--off", action="store_true", help="Restore standard routing")
        if op == "new":
            cmd.add_argument("--auto", action="store_true", help="Use compulsory-only intake")
            cmd.add_argument("kind")
            cmd.add_argument("--country", default="")
            cmd.add_argument("--also", nargs="+", default=[])
            cmd.add_argument("--flags", nargs="+", choices=FLAGS, default=[])
        if op == "release":
            cmd.add_argument("revision")
            for flag in (
                "--applicant-approved",
                "--editor-approved",
                "--payment-cleared",
            ):
                cmd.add_argument(flag, required=True, action="store_true")
    args = parser.parse_args()
    if not re.fullmatch("[A-Z0-9][A-Z0-9_-]{1,39}", args.case):
        parser.error("Use a short uppercase case ID.")
    if args.action == "new":
        kinds = [args.kind, *args.also]
        preflight(kinds, args.country)
        if set(kinds) - KINDS.keys():
            parser.error(
                "Unsupported output. Use the supported kinds in Guide/skills.md."
            )
    workspace = args.workspace.resolve()
    if (workspace / "Cases").is_symlink():
        parser.error("Cases must be a local directory")
    if args.action == "new" and workspace != BASE:
        workspace.mkdir(parents=True, exist_ok=True)
        ignore = workspace / ".gitignore"
        if ignore.is_symlink():
            parser.error("Use a local .gitignore")
        lines = ignore.read_text().splitlines() if ignore.exists() else []
        missing = [x for x in ("Cases/", "Clients/", ".firecrawl/") if x not in lines]
        if missing:
            with ignore.open("a") as f:
                f.write("\n" + "\n".join(missing) + "\n")
    folder = workspace / "Cases" / args.case
    if folder.is_symlink() or any(
        (folder / n).is_symlink()
        for n in ["input", "public", "working", "review", "delivery", "final"]
    ):
        parser.error("Use local case folders.")
    try:
        if args.action == "new":
            new(
                folder, args.kind, args.country, args.also, args.flags, args.client,
                auto=args.auto,
            )
        elif args.action == "auto":
            auto_mode(folder, enabled=not args.off)
        elif args.action == "organize":
            homes(folder, json.loads((folder / "case.json").read_text()), args.client)
        elif args.action == "find":
            print(excerpts(folder, args.query, args.limit))
        elif args.action == "before-edit":
            snapshot(folder, json.loads((folder / "case.json").read_text()))
        elif args.action == "suggest":
            suggestions = suggest(folder, json.loads((folder / "case.json").read_text()))
            print(json.dumps(suggestions, ensure_ascii=False, indent=2))
        elif args.action == "pages":
            files = dict(inputs(folder))
            name = args.file if args.file.startswith("input/") else "input/" + args.file
            if name not in files:
                raise ValueError("Select a file under this case's input folder.")
            capture(folder, name, files[name], args.pages, args.match, args.region)
        elif args.action == "read":
            c = json.loads((folder / "case.json").read_text())
            preflight([d["kind"] for d in c["documents"]], c["destination"])
            read(folder)
            plan(folder, json.loads((folder / "case.json").read_text()))
        elif args.action == "route":
            plan(folder, json.loads((folder / "case.json").read_text()), full=args.full)
        elif args.action in ("review", "final"):
            review(folder, finish=args.action == "final")
        else:
            review(folder, args.revision)
    except (KeyError, ValueError, TypeError, OSError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
