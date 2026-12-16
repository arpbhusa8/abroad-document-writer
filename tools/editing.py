"""Local English proofreading after Humanizer, using pinned upstream checks."""

import json, runpy, subprocess
from functools import cache
from .routes import SKILLS


@cache
def tool(name, method):
    return runpy.run_path(str(SKILLS / "aigc-reduce" / "scripts" / (name + ".py")))[
        method
    ]


def bodies(c):
    return [[p["answer"].strip() for p in d["parts"]] for d in c["documents"]]


def snapshot(folder, c):
    work = folder / "working"
    work.mkdir(exist_ok=True)
    (work / "before-edit.json").write_text(json.dumps(bodies(c), ensure_ascii=False))
    print("Saved pre-Humanizer text for fact comparison.")


def editable(c, document):
    return c.get("assistance") == "editing permitted" and document["kind"] not in (
        "commonapp", "ucas", "outline", "evidence", "funding"
    )


def suggest(folder, c):
    parts = [
        {"part": f"D{i}.{j}", "text": part["answer"]}
        for i, document in enumerate(c["documents"], 1)
        if editable(c, document)
        for j, part in enumerate(document["parts"], 1)
        if part["answer"].strip()
    ]
    if not parts:
        return []
    if not (folder / "working/before-edit.json").is_file():
        raise ValueError("Save the verified draft with before-edit before editing.")
    script = SKILLS / "stealth-humanizer/scripts/suggest.mjs"
    try:
        result = subprocess.run(
            ["node", str(script)], input=json.dumps(parts), text=True,
            capture_output=True, check=True, timeout=30,
        )
    except FileNotFoundError as exc:
        raise ValueError("Install Node.js to run StealthHumanizer.") from exc
    except subprocess.SubprocessError as exc:
        raise ValueError("Local StealthHumanizer failed. The draft is unchanged.") from exc
    return json.loads(result.stdout)


def audit(folder, c):
    work = folder / "working"
    work.mkdir(exist_ok=True)
    original = work / "before-edit.json"
    original_data = json.loads(original.read_text()) if original.exists() else None
    errors = []
    reports = []
    for i, (d, parts) in enumerate(zip(c["documents"], bodies(c))):
        if not editable(c, d):
            continue
        text = "\n\n".join(parts)
        if not text:
            continue
        scan = tool("aigc_scan_en", "scan")(text)
        report = {
            "document": i + 1,
            "summary": scan["summary"],
            "review": scan["edit_targets"],
            "comparisons": [],
        }
        if original_data is not None:
            if i >= len(original_data) or len(original_data[i]) != len(parts):
                errors.append(
                    "Document structure changed. Verify the source draft and refresh before-edit."
                )
            else:
                for j, (a, b) in enumerate(zip(original_data[i], parts), 1):
                    result = tool("fact_gate_en", "compare")(a, b)
                    report["comparisons"].append(result)
                    if result["status"] != "pass":
                        errors.append(
                            f"D{i + 1}.{j} lost protected facts during editing. See working/edit-audit.json."
                        )
        reports.append(report)
    (work / "edit-audit.json").write_text(
        json.dumps(reports, ensure_ascii=False, indent=2)
    )
    return errors
