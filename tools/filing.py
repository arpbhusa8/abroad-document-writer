"""Client-facing local folders. Never open or change operator-supplied reports."""

import json, os, re, shutil
from .routes import country

LABELS = {
    "gs": "GS",
    "sop": "SOP",
    "form": "Provider Form",
    "partner": "Partner Statement",
    "cover": "Cover Letter",
    "proposal": "Research Proposal",
    "research": "Research Statement",
    "motivation": "Motivation Letter",
    "commonapp": "Common App",
    "ucas": "UCAS",
    "relationship": "Relationship Story",
    "funding": "Funding Plan",
    "plan": "Short Plan",
    "outline": "Assignment Outline",
    "refusal": "Prior Decision",
    "ambassador": "Ambassador",
    "interview": "Interview",
    "evidence": "Evidence",
}
CHECK = "Plagiarism and AI Check"


def component(s):
    s = " ".join(s.split())
    if (
        not s
        or s.startswith(".")
        or len(s.encode()) > 160
        or re.search(r"[/\\:\x00-\x1f]", s)
    ):
        raise ValueError("Use a valid client or country name without path separators.")
    return s


def directory(parent, name):
    p = parent / name
    if p.is_symlink():
        raise ValueError("Unexpected folder link in client filing.")
    p.mkdir(mode=0o700, exist_ok=True)
    return p


def homes(folder, c, client=None):
    config = folder / "filing.json"
    record = json.loads(config.read_text()) if config.exists() else {}
    client = component(client or record.get("client") or "")
    if record and client != record["client"]:
        raise ValueError(
            "Case already filed under a different name. Check the case ID."
        )
    code = country(c["destination"])
    suffix = (
        code.upper() if code != "other" else component(c["destination"] or "Pending")
    )
    root = directory(
        folder.parent.parent if folder.parent.name == "Cases" else folder.parent,
        "Clients",
    )
    result = {}
    for kind in dict.fromkeys(d["kind"] for d in c["documents"]):
        label = LABELS[kind] + " " + suffix
        parent = directory(root, label)
        for name in [client, f"{client} ({folder.name})"]:
            home = parent / name
            if home.is_symlink():
                raise ValueError("Client folder must be local.")
            marker = home / ".case-id"
            if not home.exists():
                home.mkdir(mode=0o700)
                marker.write_text(folder.name)
                break
            if (
                marker.is_file()
                and not marker.is_symlink()
                and marker.read_text() == folder.name
            ):
                break
        else:
            raise ValueError("Both client folder names are occupied.")
        link = home / "Inputs"
        original = folder / "input"
        if original.is_symlink() or not original.is_dir():
            raise ValueError("Check original case input folder.")
        if not link.is_symlink():
            link.symlink_to(os.path.relpath(original, home), target_is_directory=True)
        if link.resolve() != original.resolve():
            raise ValueError("Inputs points to the wrong case.")
        directory(home, "Output")
        checks = directory(home, CHECK)
        for sub in ("To upload", "Reports"):
            directory(checks, sub)
        result[kind] = home
        print(home)
    if not record:
        config.write_text(json.dumps({"client": client}, ensure_ascii=False))
    return result


def file_pack(folder, c, out, approved, ready=False):
    if not (folder / "filing.json").exists():
        return
    paths = homes(folder, c)
    for i, doc in enumerate(c["documents"], 1):
        kind = doc["kind"]
        home = paths[kind]
        stem = f"{i}-{kind}"
        if approved:
            target = directory(
                directory(home / "Output", "Ready for approval")
                if ready
                else home / "Output",
                out.name,
            )
            files = [out / (stem + ".docx"), *out.glob(stem + "-*.txt")]
            if i == 1 and (out / "Supporting links.docx").is_file():
                files.append(out / "Supporting links.docx")
        else:
            target = directory(home / CHECK / "To upload", out.name)
            directory(home / CHECK / "Reports", out.name)
            files = [out / (stem + ".docx")]
        for src in files:
            dest = target / src.name
            if dest.is_symlink():
                raise ValueError("Unexpected link in client output.")
            if not dest.exists():
                with src.open("rb") as inp, dest.open("xb") as output:
                    shutil.copyfileobj(inp, output)
