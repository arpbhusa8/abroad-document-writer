# Choosing the right skills

[Detailed scenario GIF](scenarios.gif) · [Static skill maps](scenarios.html) · [Client filing and Turnitin](filing.md)

[View the Blueprint diagram](workflow.html) or [watch the walkthrough](workflow.gif).

Ask in plain language. Codex reads [sop-router](../.agents/skills/sop-router/SKILL.md), chooses the destination and deliverables, then loads the relevant subskills. The local selector uses the structured order in case.json. It does not infer instructions from a letterhead, an old SOP or a competitor university in a comparison. If the student changes destination, start a separate application.

## Examples

| Request | Command Codex runs for a new order | What gets checked together |
| --- | --- | --- |
| Common App first-year essay | `uv run desk.py new NP110 commonapp` | Prompt fit, personal detail, reflection, original voice and word count |
| Australian GS, long SOP and spouse support letter | `uv run desk.py new NP101 gs --also sop partner --flags evidence` | Personal history, sponsors, travel plans, provider, earnings and benefits across the three narratives |
| Australian provider questionnaire for a diploma pathway | `uv run desk.py new NP102 form --country AU --flags pathway funding` | Actual prompts, two sets of fees, transfer conditions and evidence |
| New Zealand study plan and seven questions | `uv run desk.py new NP103 sop --country NZ --also form --flags funding` | Exact questions and year-by-year funding |
| UK MRes SOP plus proposal | `uv run desk.py new NP104 sop --country UK --also proposal --flags research` | Proposed question, scope, method and department fit |
| Korean study plan with cover letter | `uv run desk.py new NP105 sop --country KR --also cover` | Current semester, language track and genuine enclosures |
| German motivation letter | `uv run desk.py new NP106 motivation --country DE` | Track, prerequisites, intended thesis and faculty |
| Canadian explanation with a past refusal | `uv run desk.py new NP107 sop --country CA --flags refusal` | Previous decision, new evidence, acceptance and funding |
| US doctoral letter and research statement | `uv run desk.py new NP108 motivation --country US --also research` | Academic motivation, prior contribution and proposed methods |

## How routing works

1. Select the primary kind and use `--also` only for additional requested outputs. For a country SOP choose `sop` and AU, NZ, CA, UK, US, DE or KR. Unknown destinations invoke a fresh official-source review. Blank destinations wait at intake. The government `gs` kind defaults to Australia. `ucas` defaults to the UK. Use `form` for a provider questionnaire, including one labelled GS.
2. Other kinds are `partner`, `cover`, `motivation`, `proposal`, `research` (research statement), `interview`, `ambassador`, `relationship` (Word storyboard), `plan` (short answer), `funding`, `refusal`, `evidence` (standalone claim index) and `outline` (assignment planning only). For supporting links alongside other work use the evidence flag. The exporter groups cited public sources automatically.
3. Add case facts as flags. `onshore` is for Australian history. `pathway` checks multiple stages. `gap`, `revision`, `refusal`, `research`, `funding`, `partner` and `evidence` add specialist work without requesting another output. Use them only when relevant. For a revised order update the existing flags and rerun intake. Preserve previous versions.
4. Run `uv run desk.py read NP101` after adding authorised records, then `uv run desk.py route NP101`. Read already selects the skills. Use route only after changes and --full to print all selected instructions. Codex applies working/skills.md once. Check the reader’s current rules before editing. Preserve the student's own text where required. The subskills are local to this workspace. Only the router is intended for implicit selection.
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

## Skill directory

- [sop-ambassador](../.agents/skills/sop-ambassador/SKILL.md) · Prepare a university ambassador or student contribution response.
- [sop-answers-link](../.agents/skills/sop-answers-link/SKILL.md) · Check related GS, provider forms, evidence and narrative statements.
- [sop-assignment-scope](../.agents/skills/sop-assignment-scope/SKILL.md) · Interpret an assignment brief separately from admissions and visa work.
- [sop-au-gs](../.agents/skills/sop-au-gs/SKILL.md) · Handle Australian Home Affairs Genuine Student answers, including conditional study history.
- [sop-au-history](../.agents/skills/sop-au-history/SKILL.md) · Reconcile an onshore Australian history and the additional GS prompt when required.
- [sop-au-provider](../.agents/skills/sop-au-provider/SKILL.md) · Interpret Australian provider-specific GS, funding and course questionnaires.
- [sop-au-sop](../.agents/skills/sop-au-sop/SKILL.md) · Prepare a requested long Australian SOP or admission statement separately from visa GS answers.
- [sop-bundle-check](../.agents/skills/sop-bundle-check/SKILL.md) · Coordinate multiple documents for one application and verify shared claims.
- [sop-ca-sop](../.agents/skills/sop-ca-sop/SKILL.md) · Draft or review a Canadian letter of explanation, study plan or Canadian admission SOP.
- [sop-cover-letter](../.agents/skills/sop-cover-letter/SKILL.md) · Build a concise cover letter from an application and actual enclosures.
- [sop-cover-link](../.agents/skills/sop-cover-link/SKILL.md) · Reconcile a cover letter, full study plan and actual enclosures.
- [sop-de-sop](../.agents/skills/sop-de-sop/SKILL.md) · Develop a German motivation letter or programme-specific SOP.
- [sop-evidence](../.agents/skills/sop-evidence/SKILL.md) · Map every relevant answer to its evidence and assemble deduplicated public links.
- [sop-family-link](../.agents/skills/sop-family-link/SKILL.md) · Check a student, dependent and relationship materials as a single family application.
- [sop-funding-plan](../.agents/skills/sop-funding-plan/SKILL.md) · Reconcile sponsor income, loans, payments and study costs.
- [sop-intake](../.agents/skills/sop-intake/SKILL.md) · Collect the minimum records for one named application and resolve missing or contradictory facts.
- [sop-interview](../.agents/skills/sop-interview/SKILL.md) · Prepare discussion prompts and feedback for a student interview.
- [sop-kr-sop](../.agents/skills/sop-kr-sop/SKILL.md) · Prepare a South Korean study plan or SOP using the actual admission or visa instructions.
- [sop-motivation](../.agents/skills/sop-motivation/SKILL.md) · Develop a motivation letter for a programme, funded position or PhD.
- [sop-nz-form](../.agents/skills/sop-nz-form/SKILL.md) · Prepare a New Zealand question-based study or funding form.
- [sop-nz-sop](../.agents/skills/sop-nz-sop/SKILL.md) · Prepare a New Zealand SOP or study plan for the specified provider or visa reader.
- [sop-other-sop](../.agents/skills/sop-other-sop/SKILL.md) · Research a destination without a dedicated country SOP skill.
- [sop-partner](../.agents/skills/sop-partner/SKILL.md) · Write or review the requested spouse or dependent statement from the correct perspective.
- [sop-pathway](../.agents/skills/sop-pathway/SKILL.md) · Verify packaged programmes, staged offers and transfer conditions.
- [sop-prior-decision](../.agents/skills/sop-prior-decision/SKILL.md) · Review previous visa decisions and supporting records with an authorised reviewer.
- [sop-provider-form](../.agents/skills/sop-provider-form/SKILL.md) · Map a custom questionnaire to its exact prompts, limits and evidence.
- [sop-relationship-story](../.agents/skills/sop-relationship-story/SKILL.md) · Organise a relationship timeline or consented photo story for a couple.
- [sop-research-fit](../.agents/skills/sop-research-fit/SKILL.md) · Connect a research degree to the applicant’s academic preparation.
- [sop-research-link](../.agents/skills/sop-research-link/SKILL.md) · Reconcile proposal, research statement, motivation letter and MRes SOP.
- [sop-research-proposal](../.agents/skills/sop-research-proposal/SKILL.md) · Support a research proposal under the institution’s own requirements.
- [sop-research-statement](../.agents/skills/sop-research-statement/SKILL.md) · Prepare a focused account of past research and proposed direction.
- [sop-review](../.agents/skills/sop-review/SKILL.md) · Verify the whole case and prepare a controlled Word review pack.
- [sop-revision](../.agents/skills/sop-revision/SKILL.md) · Revise an existing statement in response to an offer change or reviewer notes.
- [sop-router](../.agents/skills/sop-router/SKILL.md) · Route any Nepal student writing request, including GS, SOP, revisions, research, partner documents and evidence packs.
- [sop-short-plan](../.agents/skills/sop-short-plan/SKILL.md) · Produce a constrained career plan or short supplementary response.
- [sop-source-research](../.agents/skills/sop-source-research/SKILL.md) · Research current public facts with Firecrawl while keeping private evidence out of searches.
- [sop-study-gap](../.agents/skills/sop-study-gap/SKILL.md) · Explain gaps, overlaps and changes of field from original records.
- [sop-uk-sop](../.agents/skills/sop-uk-sop/SKILL.md) · Handle direct UK university SOPs, taught courses and research degrees.
- [sop-commonapp](../.agents/skills/sop-commonapp/SKILL.md) · Coach the first-year personal essay. Defaults to the US unless another destination is supplied.
- [sop-uk-ucas](../.agents/skills/sop-uk-ucas/SKILL.md) · Coach a student on a UCAS undergraduate personal statement using the current three-question format.
- [sop-us-sop](../.agents/skills/sop-us-sop/SKILL.md) · Support a US undergraduate essay or graduate SOP under its actual admissions prompt.
- [sop-voice](../.agents/skills/sop-voice/SKILL.md) · Review permitted writing with Humanizer, Rephrasy, StealthHumanizer and the aigc-reduce fact checks.
