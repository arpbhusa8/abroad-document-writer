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
    "jp": ("Japan", "jpn"),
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
    if ks - {"ucas", "evidence", "funding"}:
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
    if names == ["assignment-scope"]:
        skill = SKILLS / "sop-assignment-scope" / "SKILL.md"
        body = ["# Assignment planning", skill.read_text()]
    else:
        skill = SKILLS / "study-abroad-writer" / "SKILL.md"
        refs = skill.parent / "references"
        code = country(c["destination"])
        countries = dict(au="australia", nz="new-zealand", ca="canada",
                         uk="united-kingdom", us="united-states", de="germany",
                         kr="south-korea", jp="japan", other="other")
        documents = {d["kind"] for d in c["documents"]}
        flags = set(c.get("flags", []))
        guides = []
        if c["destination"].strip():
            guides.append("countries/" + countries[code] + ".md")
        if documents & {"gs", "sop", "form", "ucas", "interview", "ambassador", "plan"}:
            guides.append("documents/sop.md")
        if documents & {"motivation", "proposal", "research"} or "research" in flags:
            guides.append("documents/research-scholarship.md")
        if documents & {"cover", "refusal"} or flags & {"refusal", "onshore", "gap", "pathway"}:
            guides.append("documents/visa-explanations.md")
        if documents & {"partner", "relationship", "funding", "evidence"} or flags & {"funding", "partner", "evidence"}:
            guides.append("documents/partner-evidence.md")
        body = [
            "# Case plan — study-abroad-writer",
            f"Read the default skill at `{skill}` and follow its five tasks. "
            "The checklist below identifies work within that skill; it does not name separate skills. "
            "Follow Guide/workflow.md for case handling. No approvals are inferred.",
            "## Relevant references",
            *[f"- `{refs / name}`" for name in ["corpus-directions.md", "routing.md", "voice.md", "evidence.md", "case-record.md", *guides, "comparison.md", "delivery.md"]],
            "## Case checklist",
            *[f"- {name.replace('-', ' ')}" for name in names],
        ]
        if "ucas" in documents:
            body.append("For UCAS, give feedback on the student's original three answers; keep coaching outside the submission.")
        if not c["destination"].strip():
            body.append("Confirm the destination and recipient before drafting.")
    work = folder / "working"
    work.mkdir(exist_ok=True)
    content = "\n\n".join(body) + "\n"
    (work / "skills.md").write_text(content)
    print(content if full else "Case plan in working/skills.md: " + " → ".join(names))
    return names


def review_rules(c):
    errors = []
    if not c["documents"]:
        return errors
    resolve(c)
    shared = {}
    for i, d in enumerate(c["documents"], 1):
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
