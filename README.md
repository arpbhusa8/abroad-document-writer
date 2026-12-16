# Abroad Document Writer

A Codex plugin for student applications from Nepal. It selects country and document skills, checks linked statements and prepares Word review packs.

## Install all 52 skills together

Clone the repository using the GitHub Code button or GitHub CLI. Private repositories require read access. From the root of the clone, run these commands in a terminal.

```sh
codex plugin marketplace add "$PWD"
codex plugin add abroad-document-writer@abroad-document-writer
```

Start a new Codex session in a private work folder and invoke `$sop-router`. For example, “Start NP101 for Sample Student, a UK MRes statement and research proposal.” The plugin includes the router, 41 specialist skills and [ten supporting skills](THIRD_PARTY.md). Installing the router file alone omits its dependencies. You can also open the full checkout as a Codex workspace without a separate plugin installation.

Install [uv](https://docs.astral.sh/uv/) for document processing. The first desk command resolves Python packages. English OCR uses Tesseract. Public web research needs the Firecrawl CLI and your own account where required. Check `firecrawl --status` before research. Keep credentials and student records out of Git. Diagram Design and i-have-adhd are available on demand.

Use a separate work folder for cases when running the installed plugin. Keep the clone for updates. Pull the latest changes and reinstall the plugin for updated snapshots. The local checkout commands below assume you are working directly in the clone.

## Auto mode

Say **“Auto mode. Prepare the Australian GS for NP101 from the supplied records.”** Codex checks the actual questions and reads existing evidence before asking for anything. It accepts equivalent records, skips optional and submission-only attachments, and requests unresolved essentials together. It continues directly to permitted files for approval when ready. Common App and UCAS retain their student-authorship rules.

| Command after `uv run desk.py` | Purpose |
| --- | --- |
| `new NP101 gs --auto` | Start a case with compulsory-only intake. |
| `auto NP101` | Enable or resume this case, index inputs and refresh the writing instructions. Export a complete checked draft when ready. |
| `auto NP101 --off` | Restore standard routing for this case. |

The setting persists per case. Codex assesses evidence, researches requirements and writes in the conversation. The CLI alone cannot draft from raw files. Auto mode never grants permission, releases files or submits an application.

## Common App personal essay

Run `uv run desk.py new NP110 commonapp` for [first-year essay coaching](.agents/skills/sop-commonapp/SKILL.md). Use existing notes or a student draft. The workflow returns private guidance on topic, prompt, structure and revision. A finished student original can be exported as Word and plain text.

## Compact workflow

The bundled [Caveman adaptation](.agents/skills/caveman/SKILL.md) keeps operational updates short. Input files, evidence, prompts, questions, coaching and finished documents retain their full wording. No new flags, hooks, credentials or background services are needed. Read working/skills.md once per changed route. Use find and pages to check the relevant passages.

Ask Codex to prepare the finished documents from the available evidence. It flags unsupported outputs first, omits optional unsupported claims and asks only about essential gaps. It writes case.json, edits where allowed and runs final. The CLI handles local checks and export. Codex performs the writing.

| Command after `uv run desk.py` | Result |
| --- | --- |
| `read NP101` | Index changed input locally. Cache up to three selected preview pages per PDF or Word file. |
| `find NP101 'scholarship\|fee' --limit 800` | Return only relevant excerpts. Default 1,200 characters, maximum 4,000. |
| `pages NP101 offer.docx --pages 1 3` | Return local screenshots for visual review. Use `--match tuition` instead to select pages by searchable text. |
| `route NP101` | Show the short route. Add `--full` only when the complete instructions are needed. |
| `before-edit NP101` | Snapshot the verified draft before Humanizer. Apply Humanizer and Rephrasy’s local humanize-ai-text skill, then save case.json. |
| `suggest NP101` | Review local StealthHumanizer alternatives with Node.js. Only changed parts appear. Save accepted edits yourself before the final aigc-reduce checks. |
| `final NP101` | Check sources, length and protected facts, create the review pack and export clean files to Cases/NP101/final/REVISION for approval. |

For just the top half of a page add `--region 0 0 100 50` to pages. The four percentage bounds are left, top, right and bottom. PDF rendering is local. Word previews use LibreOffice or macOS Quick Look with Brave or Playwright Chromium. Preview pagination can differ. Without a renderer inspect original records and local text. Screenshots also consume tokens when viewed. Reuse confirmed facts and avoid loading whole files. Clean files do not imply approval or submission. The English scanner is a proofreading aid and gives no Turnitin score.

## Guides

[Detailed scenario GIF](Guide/scenarios.gif) · [Static skill maps](Guide/scenarios.html) · [Client filing and Turnitin](Guide/filing.md)

**Start with the [student questionnaire](Guide/Student%20questionnaire.docx).** For staff, use the [document checklist and Romanised Nepali message](Guide/intake.md). The private source archive and student records are excluded from this repository.

[Workflow diagram](Guide/workflow.html) · [Animated walkthrough](Guide/workflow.gif) · [Skill catalogue](Guide/skills.md)

## Start a real case

Open this directory in a new Codex conversation. Use a neutral case ID and say something like this.

> Start NP001 for an Australian GS. Create the intake folder. Use the student’s own words, check the current instructions with Firecrawl and give me one short list of missing information in Romanised Nepali. Prepare a Word review pack with separate evidence when the facts are ready.

Place authorised, preferably redacted files in `Cases/NP001/input/`. Tell Codex “Read NP001 and continue.” Keep each application separate. For a changed offer say “Revise NP001 against the new offer and show me which answers and evidence changed.” For provider forms, admission SOPs and partner letters, specify the reader and attach the original questions.

The [operating guide](Guide/workflow.md) tells Codex how to read the documents, research public claims, prepare the case, edit where permitted and generate files. You do not need to hand-edit the JSON. The local tools use uv, Python and Tesseract for English image text. The writing and research steps run in the conversation. This is an assisted workflow. It does not run in the background, contact students, access payment records or submit applications.

## What I found

The archive mixes prompts, fee messages, previous clients, repeated drafts, comparisons, supporting records and academic work. It has 99 Word sections, 4,223 body paragraphs including blanks, 20 tables and 129 image placements representing 110 different images. Four sections have no extracted body text. Section numbers identify locations in this copy, not clients or outcomes.

The most useful thing to automate is the repeated check from each claim back to its source. A new offer can change the campus, costs, scholarship, available units and living plan at once. A fluent rewrite can leave every old number intact.

| Finding | Where to see it | Change in practice |
| --- | --- | --- |
| 20 of 100 answers exceeded 150 words. Ten of the 25 sampled sets had at least one overrun. The median was 148. | [Counts by section](Guide/counts.csv). Section 48 exceeded the benchmark in all four fields. | Count each whole answer. Shorten repeated claims and keep room for student edits. Follow the current provider form where its rules differ. |
| A nursing degree and school completion appear together in a mixed draft. Elsewhere an MSc changes to an MRes. | Sections 1, 13 and 25 | Confirm one person, one offer version and one course title. Compare headings and body. |
| An education loan would exceed two years of gross pay even at the high end of the cited range. | Section 1, paragraphs 98 and 103 | Test the claim before writing it. Separate earnings from available repayments. |
| The same opening about ties to Nepal appears 17 times. A community participation phrase appears 16 times. Fourteen paragraphs contain two or more consecutive asterisks. | Archive-wide counts include samples and revisions. | Interview the student, remove stock wording and check unfinished fields. |
| A failed course lookup, senior salaries and a missing test score in OCR could all produce misleading claims. | [Image audit](Guide/images.md), sections 49, 62 and 78 | Read originals, verify exact roles and log sources by question. |

The length audit uses 25 comparable four-question drafts, joins paragraphs, counts whitespace-separated words and excludes headings, link lists, an alternate answer, a separate plan and editorial notes. It describes drafts. There is no reliable submission, visa outcome or detector history from which to infer success rates. With authorised access to the original private archive, reproduce it with `python3 tools/audit.py "GS work3 .docx"`. Use the live form for the final count.

## Read the work

- [Sections 1 to 31](Guide/early-sections.md) cover client handling, source requests, partner statements, Korea, the UK, the US, Canada, New Zealand and Germany.
- [Sections 32 to 99](Guide/later-sections.md) cover GS variations, evidence packs, long statements, repeat material and paragraph-level checks.
- [Writing guide](Guide/voice.md) explains which parts of the house style to preserve, with an anonymised edit. [Official guidance](Guide/rules.md) distinguishes visa answers from admissions writing and covers authorship and paid assistance.
- [Example GS](Example/1-gs.docx), [short SOP](Example/2-sop.docx), [supporting links](Example/Supporting%20links.docx) and [private checks](Example/QA.txt) use one fictional student. The course is real. The example illustrates file structure and voice. Its short answers are not an assessment of visa sufficiency.

## What still needs a person

The script checks limits, sources, figures present in cited notes, optional sums, placeholders, duplicate paragraphs and changes to inputs. A matching number alone cannot verify a claim. A reviewer must compare originals and check spelling, chronology, currency, sponsorship, genuine intentions, programme fit and disclosure rules. English OCR can miss handwriting, mixed pages and Nepali text. Independent confirmation of consent, payment and student approval remains with staff. Never promise a detector result. No detector was run here.

The examples and automated tests use synthetic data. Run `uv run test_desk.py` and `python3 -m unittest test_routes` to repeat the checks. For the first live case, compare the pack with a writer's independent review and log missed corrections before increasing volume. Track unresolved claims, corrections after approval and time per case. Use the research skills to keep proposals consistent with related SOPs. Assignment planning stays separate. Slide production needs a presentation tool.
