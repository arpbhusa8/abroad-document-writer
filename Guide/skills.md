# Choosing the right skills

[Detailed scenario GIF](scenarios.gif) · [Static skill maps](scenarios.html) · [Client filing and Turnitin](filing.md)

[View the Blueprint diagram](workflow.html).

Ask in plain language. Codex reads [sop-router](../.agents/skills/sop-router/SKILL.md), chooses the destination and deliverables, then applies study-abroad-writer and its relevant reference guides. The local selector uses the structured order in case.json. It does not infer instructions from a letterhead, an old SOP or a competitor university in a comparison. If the student changes destination, start a separate application.

## Examples

| Request | Command Codex runs for a new order | What gets checked together |
| --- | --- | --- |
| Australian GS, long SOP and spouse support letter | `uv run desk.py new NP101 gs --also sop partner --flags evidence` | Personal history, sponsors, travel plans, provider, earnings and benefits across the three narratives |
| Australian provider questionnaire for a diploma pathway | `uv run desk.py new NP102 form --country AU --flags pathway funding` | Actual prompts, two sets of fees, transfer conditions and evidence |
| New Zealand study plan and seven questions | `uv run desk.py new NP103 sop --country NZ --also form --flags funding` | Exact questions and year-by-year funding |
| UK MRes SOP plus proposal | `uv run desk.py new NP104 sop --country UK --also proposal --flags research` | Proposed question, scope, method and department fit |
| Korean study plan with cover letter | `uv run desk.py new NP105 sop --country KR --also cover` | Current semester, language track and genuine enclosures |
| German motivation letter | `uv run desk.py new NP106 motivation --country DE` | Track, prerequisites, intended thesis and faculty |
| Canadian explanation with a past refusal | `uv run desk.py new NP107 sop --country CA --flags refusal` | Previous decision, new evidence, acceptance and funding |
| US doctoral letter and research statement | `uv run desk.py new NP108 motivation --country US --also research` | Academic motivation, prior contribution and proposed methods |

## How routing works

1. Select the primary kind and use `--also` only for additional requested outputs. For a country SOP choose `sop` and AU, NZ, CA, UK, US, DE, KR or JP. Unknown destinations invoke a fresh official-source review. Blank destinations wait at intake. The government `gs` kind defaults to Australia. `ucas` defaults to the UK. Use `form` for a provider questionnaire, including one labelled GS.
2. Other kinds are `partner`, `cover`, `motivation`, `proposal`, `research` (research statement), `interview`, `ambassador`, `relationship` (Word storyboard), `plan` (short answer), `funding`, `refusal`, `evidence` (standalone claim index) and `outline` (assignment planning only). For supporting links alongside other work use the evidence flag. The exporter groups cited public sources automatically.
3. Add case facts as flags. `onshore` is for Australian history. `pathway` checks multiple stages. `gap`, `revision`, `refusal`, `research`, `funding`, `partner` and `evidence` add targeted checks without requesting another output. Use them only when relevant. For a revised order update the existing flags and rerun intake. Preserve previous versions.
4. Run `uv run desk.py read NP101` after adding authorised records, then `uv run desk.py route NP101`. Codex follows the default skill and reference paths listed in working/skills.md. Check the reader’s current rules before editing. Preserve the student's own text where required. The router supports intake and the default skill owns writing.
5. Use [the review process](workflow.md) before release. The tool checks structured data and limits. Codex and the reviewer still compare the actual prose and verify the evidence. No skill gives legal advice or grants approval.

## Shared facts

For different documents in the same case, use one checked source per fact. Include the ID in the relevant part's sources. Each document's optional shared map connects that fact to a key. Give the source a normalised value. Use consistent ISO dates, currencies, periods and units. Separate tuition before and after awards and separate marriage registration from the ceremony.

```json
{
  "sources": {
    "O1": {"type":"record","where":"input/offer.pdf#page 1","fact":"The campus is Melbourne.","value":"Melbourne","checked":true}
  },
  "documents": [
    {"kind":"gs","shared":{"campus":"O1"},"parts":[{"sources":["O1"]}]},
    {"kind":"sop","shared":{"campus":"O1"},"parts":[{"sources":["O1"]}]}
  ]
}
```

This fragment shows the additional fields only. If a different cited source says another campus, the same key with conflicting values blocks review. A claim missing from the map still needs manual comparison. Keep each author's individual intentions separate.

## Default skill and references

- [study-abroad-writer](../.agents/skills/study-abroad-writer/SKILL.md) — audited default writing, research, evidence, voice, comparison and delivery instructions.
- [sop-router](../.agents/skills/sop-router/SKILL.md) — compatibility entry point for structured case handling.
- [sop-assignment-scope](../.agents/skills/sop-assignment-scope/SKILL.md) — separate planning for coursework only.

The route checklist retains the existing document kinds and flags. Its task labels are internal checks, not standalone writing skills. The default skill's country and document references control the prose and format. 
