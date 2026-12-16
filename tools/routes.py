"""Resolve a case to local Codex instructions. Only structured values select paths."""

from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / ".agents/skills"
COUNTRIES = {
    "au": ("Australia", "aus"),
    "nz": ("New Zealand", "nzl"),
    "ca": ("Canada", "can"),
    "uk": (
        "United Kingdom",
        "gb",
        "gbr",
        "England",
        "Scotland",
        "Wales",
        "Northern Ireland",
    ),
    "us": ("United States", "usa", "United States of America"),
    "de": ("Germany", "deu"),
    "kr": ("South Korea", "Korea", "Republic of Korea", "kor"),
}


def country(value):
    norm = lambda x: "".join(x.casefold().replace(".", "").split())
    return next(
        (k for k, v in COUNTRIES.items() if norm(value) in map(norm, (k, *v))), "other"
    )


KINDS = {
    "gs": "au-gs",
    "sop": None,
    "form": "provider-form",
    "partner": "partner",
    "cover": "cover-letter",
    "motivation": "motivation",
    "proposal": "research-proposal",
    "research": "research-statement",
    "interview": "interview",
    "ambassador": "ambassador",
    "relationship": "relationship-story",
    "commonapp": "commonapp",
    "ucas": "uk-ucas",
    "plan": "short-plan",
    "funding": "funding-plan",
    "refusal": "prior-decision",
    "evidence": "evidence",
    "outline": "assignment-scope",
}
FLAGS = (
    "onshore",
    "pathway",
    "revision",
    "refusal",
    "research",
    "funding",
    "partner",
    "evidence",
    "gap",
)
FIELDS = {"gs", "form", "ucas", "interview"}
RESEARCH = {"proposal", "research"}
FAMILY = {"partner", "relationship"}


INTAKE_RULE = (
    "At intake, check supplied client records and confirmed permissions first. "
    "Request missing compulsory documents together once, explaining why each is required. "
    "Include only essential unresolved facts, conflicts or permissions. "
    "If nothing compulsory is missing, proceed without questions. "
    "Prepare every permitted document from supplied facts without inventing details. "
    "Optional records and submission-only attachments never delay writing. "
    "Treat later requests for examples as internal checks unless compulsory. "
    "Respect recipient authorship rules."
)


AUTO_RULE = """## Auto mode

Prepare the requested outputs now. Use the minimum evidence needed to write each one.
Identify the reader, task and prompt from the request and authorized records. Verify
public instructions yourself. Choose the structure and tone. Treat checklists and
specialist requests for examples as internal guidance. Never send a questionnaire.
Accept confirmed answers or equivalent records where allowed. Request a specific
file only when the recipient requires that file for preparation or no equivalent
can establish an essential fact. Omit unsupported optional claims. Ignore missing
submission-only attachments for writing. Never assume consent or authorship.

For each document, update needs in case.json with outstanding preparation gaps only.
Each entry has stage "preparation", item and reason. Resolve entries when evidence
arrives. Refresh with route ID before asking. Use one short request for all remaining
essentials, naming the affected outputs. Never repeat a request already answered.
If none remain, skip intake questions. Complete independent work now, recording
blocked outputs privately outside the active export. Preserve coaching restrictions.
Draft, check and run final ID for permitted work. Return files for approval.
Never release, send or submit automatically."""


def preparation_gaps(c):
    """Group unresolved writing requirements across outputs, preserving case order."""
    if c.get("auto") is not True:
        return []
    gaps = {}
    for i, doc in enumerate(c["documents"], 1):
        for need in doc.get("needs", []):
            if not isinstance(need, dict) or need.get("stage") not in (
                "preparation", "optional", "submission"
            ):
                raise ValueError(f"D{i} needs a valid requirement stage.")
            if need["stage"] != "preparation":
                continue
            if not all(
                isinstance(need.get(k), str) and need[k].strip()
                for k in ("item", "reason")
            ):
                raise ValueError(f"D{i} needs an item and reason for preparation.")
            item = " ".join(need["item"].split())
            _, reasons = gaps.setdefault(item.casefold(), (item, []))
            reason = f"D{i} {doc['kind']} — {need['reason'].strip()}"
            if reason not in reasons:
                reasons.append(reason)
    return [f"{item} ({', '.join(reasons)})" for item, reasons in gaps.values()]


def preflight(kinds, destination=""):
    warnings = []
    for k in kinds:
        if k not in KINDS:
            warnings.append(
                f"{k}: no drafting directive. Continue supported work separately."
            )
        elif k == "commonapp":
            warnings.append(
                "Common App supports coaching and formatting the student's own essay only."
            )
        elif k == "ucas":
            warnings.append(
                "UCAS: feedback and student original only. No generated submission."
            )
        elif k == "outline":
            warnings.append("Assignment: planning only. No assessed submission.")
        elif k == "relationship":
            warnings.append(
                "Relationship story: Word storyboard only. No automatic slides or PDF."
            )
        elif k == "sop" and destination and country(destination) == "other":
            warnings.append(
                "No dedicated SOP skill for this destination. Use the general SOP and verify instructions."
            )
        else:
            skill = KINDS[k] or country(destination) + "-sop"
            if not (SKILLS / ("sop-" + skill) / "SKILL.md").is_file():
                warnings.append(f"{k}: missing drafting skill sop-{skill}.")
    print(
        "Step 1 | "
        + (
            " ".join(warnings)
            if warnings
            else "Requested document types have drafting instructions."
        )
    )
    print(INTAKE_RULE)
    return warnings


def resolve(c):
    code = country(c["destination"])
    kinds = [d["kind"] for d in c["documents"]]
    ks = set(kinds)
    flags = set(c.get("flags", []))
    if ks - KINDS.keys() or flags - set(FLAGS):
        raise ValueError("Unknown document type or flag. Check Guide/skills.md.")
    if "gs" in ks and code != "au":
        raise ValueError(
            "Government GS is an Australian route. Confirm destination and recipient."
        )
    if "ucas" in ks and code != "uk":
        raise ValueError("Confirm UK UCAS application.")
    if "onshore" in flags and code != "au":
        raise ValueError("Onshore study history here is specific to Australia.")
    if "outline" in ks and len(kinds) > 1:
        raise ValueError("Keep assignment planning separate from applications.")
    if "outline" in ks:
        return ["assignment-scope"]
    steps = ["intake"]
    if not c["destination"].strip():
        return steps
    if "revision" in flags:
        steps += ["revision"]
    if "onshore" in flags or ("gs" in ks and c.get("extra_gs") is True):
        steps += ["au-history"]
    if "gap" in flags:
        steps += ["study-gap"]
    if "pathway" in flags:
        steps += ["pathway"]
    if "refusal" in flags or "refusal" in ks:
        steps += ["prior-decision"]
    if (
        "funding" in flags
        or ks & {"gs", "partner", "funding", "refusal"}
        or ("sop" in ks and code in ("nz", "ca", "au", "kr"))
    ):
        steps += ["funding-plan"]
    steps += ["source-research"]
    if "form" in ks and code == "nz":
        steps += ["nz-form"]
    if "form" in ks and code == "au":
        steps += ["au-provider"]
    if "motivation" in ks and code == "de":
        steps += ["de-sop"]
    if "research" in flags or ks & RESEARCH:
        steps += ["research-fit"]
    # Build the study plan before its narrative, and the principal statement before its cover.
    for kind in sorted(
        kinds,
        key=lambda k: {
            "proposal": 0,
            "research": 1,
            "relationship": 2,
            "partner": 5,
            "cover": 6,
            "evidence": 7,
        }.get(k, 3),
    ):
        if kind != "evidence":
            steps.append(KINDS[kind] or code + "-sop")
    if ks - {"commonapp", "ucas", "evidence", "funding"}:
        steps += ["voice"]
    if ks & FAMILY or "partner" in flags:
        steps += ["family-link"]
    if (ks & RESEARCH or "research" in flags) and (
        len(kinds) > 1 or "research" in flags
    ):
        steps += ["research-link"]
    if ks & {"gs", "form"} and len(kinds) > 1:
        steps += ["answers-link"]
    if "cover" in ks:
        steps += ["cover-link"]
    if len(kinds) > 1:
        steps += ["bundle-check"]
    if (
        ks & {"gs", "form", "evidence"}
        or "evidence" in flags
        or any(s.get("type") == "public" for s in c.get("sources", {}).values())
    ):
        steps += ["evidence"]
    steps += ["review"]
    return list(dict.fromkeys(steps))


def plan(folder, c, full=False):
    names = resolve(c)
    body = [
        "# Skills for this case",
        INTAKE_RULE,
        "Apply these instructions in order within Guide/workflow.md. No approvals are inferred.",
    ]
    if c.get("auto") is True:
        body.append(AUTO_RULE)
    for i, name in enumerate(names, 1):
        text = (SKILLS / ("sop-" + name) / "SKILL.md").read_text()
        body.append(f"## {i}. sop-{name}\n\n" + text.split("---", 2)[2].strip())
    work = folder / "working"
    work.mkdir(exist_ok=True)
    content = "\n\n".join(body) + "\n"
    (work / "skills.md").write_text(content)
    print(
        content
        if full
        else "Skills in working/skills.md: "
        + " → ".join(
            "voice (Humanizer → Rephrasy → StealthHumanizer → aigc-reduce)" if n == "voice" else n for n in names
        )
    )
    if c.get("auto") is True:
        print("Auto mode enabled. Apply working/skills.md.")
        gaps = preparation_gaps(c)
        if gaps:
            print("Outstanding preparation needs to verify:")
            for gap in gaps:
                print("- " + gap)
    return names


def review_rules(c):
    errors = preparation_gaps(c)
    if not c["documents"]:
        return errors
    resolve(c)
    shared = {}
    for i, d in enumerate(c["documents"], 1):
        if d["kind"] == "commonapp":
            if c.get("assistance") != "student original":
                errors.append("Use student original for Common App. Keep coaching separate.")
            parts = d["parts"]
            if len(parts) != 1 or parts[0].get("heading", "").strip():
                errors.append("Common App needs one essay without a prompt heading.")
            elif not 250 <= len(parts[0]["answer"].split()) <= 650:
                errors.append("Common App personal essay requires 250 to 650 words.")
        if d["kind"] == "ucas":
            answers = [p["answer"].strip() for p in d["parts"]]
            if (
                len(answers) != 3
                or min(map(len, answers)) < 350
                or sum(map(len, answers)) > 4000
            ):
                errors.append(
                    "UCAS requires three fields, at least 350 characters each and 4000 total at most."
                )
            if c["assistance"] != "student original":
                errors.append(
                    "Use student original for UCAS. Give feedback separately."
                )
        # Same fact key means identical scope. Never compare prose or private narrator-specific fields.
        for key, source_id in d.get("shared", {}).items():
            src = c["sources"].get(source_id, {})
            if not any(source_id in p["sources"] for p in d["parts"]):
                errors.append(f"D{i} shared field {key} has no cited source.")
            if src.get("checked") is not True or not str(src.get("value", "")).strip():
                errors.append(
                    f"D{i} verify shared field {key} and its normalised value."
                )
            elif shared.setdefault(key, src["value"]) != src["value"]:
                errors.append(
                    f"D{i} conflicting shared field {key}. Reconcile every linked document."
                )
    return errors
