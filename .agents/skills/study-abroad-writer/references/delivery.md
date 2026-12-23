# Editing and delivery

## Sample-led local editing passes

1. Compare the draft against the actual numbered exemplar first. When a phrase still sounds impersonal, consult the bundled [blader/humanizer](https://github.com/blader/humanizer/tree/772ddef05eaca885ea74a24eb3ff56c96a200a3b) 5.0.2 [reference](humanizer.md) for eligible prose. The [MIT notice](humanizer-LICENSE.txt) accompanies it. Apply the voice guide and the recipient's rules first. Compare the rewrite with the original and verified record. Keep the level of certainty, timing, attribution and meaning of every claim.
2. [Turnitout-Humanizer](https://github.com/AhmadHassan-BTed/Turnitout-Humanizer/tree/9bced833444a997e2ab43c91f837c75a49ad93d1) is an external reference for length control and repetition review. Its [proprietary licence](https://github.com/AhmadHassan-BTed/Turnitout-Humanizer/blob/9bced833444a997e2ab43c91f837c75a49ad93d1/LICENSE) is separate. For an optional manual cross-check on non-sensitive sample prose, see the project's [pattern report](https://ahmadhassan-bted.github.io/Turnitout-Humanizer/report.html) and [word limit guide](https://ahmadhassan-bted.github.io/Turnitout-Humanizer/word-limit-guide.html). Use this skill's local checks for all applicant material. Keep the form, names, declarations, amounts, citations and technical terms intact. Compare repeated ideas as well as exact sentences. Preserve deliberate callbacks in the applicant’s narrative and cut unnecessary repetition before shortening concrete evidence. Never mechanically replace words or promise detector results.

## Form fields

Use a private temporary folder and one UTF-8 text file per answer, without labels. Run commands from the skill directory with the actual paths. Examples for the visa GS form and UCAS respectively:

```sh
python3 scripts/check.py --max-words 150 q1.txt q2.txt q3.txt q4.txt
python3 scripts/check.py --min-chars 350 --total-chars 4000 a.txt b.txt c.txt
```

Include conditional fields. For other forms use the actual limits, including `--max-chars` when appropriate. Counter trims outer whitespace, normalises line endings and counts whitespace-separated words and Unicode code points including internal spaces. Combined counts sum the supplied fields without separators. Review warnings on repeated sentences. A nonzero exit means resolve a flagged issue before delivery. Local counts are estimates. Check the portal's counting method when available and leave margin for differences. Never paste sensitive data into a website just to test length.

Return clean answers in order with clearly separate field labels. Supply an easy-to-copy plain text file for larger sets. Keep counts and internal instructions outside answer bodies. Preserve the corpus’s numbered or grouped Supporting Links lists immediately after the relevant answer in the reading/evidence copy. Include links in native answer fields only when the recipient allows them and the field cap permits. For a portal use its native fields, even if providing an editable reading copy too.

## Stand-alone files

Use a required template or existing document first. Preserve its layout, sections, headers, signature spaces and mandatory language. For an unconstrained English letter or SOP, default to A4 with 25 mm margins, 12 pt Times New Roman, justified body and clear bold topic headings in long statements, following the closest completed exemplar. Use consistent spacing and meaningful evidence sections, tables or captions if called for. Adapt page size and format to the recipient. Provide an editable DOCX and a submission PDF when appropriate. Identify the exact file to submit if only one format is accepted.

The optional local exporter handles simple letters and essays. It uses Python with python-docx and Typst via uv. Create a private UTF-8 source with one paragraph per line. Start a centred title with `# `, a heading with `## ` or an address, salutation or closing line with `> `. Ordinary lines become justified paragraphs. Blank lines are ignored. Use inline Markdown links such as `[graduate vacancy and salary](https://example.com/vacancy)` for verified public sources when the recipient permits them. The exporter creates clickable links in both DOCX and PDF. Other markup prints literally. Do not use this helper for forms, tables, mandatory templates, formatted bibliographies or special layouts. Use a suitable document editor for those.

```sh
uv run scripts/export.py final.txt Statement.docx
uv run scripts/export.py final.txt Statement.pdf
```

Use new file names. If the helper is unavailable, use another local renderer. The two outputs are rendered separately and may paginate differently. Open the DOCX, extract and compare the visible text from each file, render the PDF and inspect every page. Check spelling of names, units, totals, fonts, glyphs, page breaks, clipped text, headings, blank pages, closing and signature placement. Verify file type, page limit and size. For linked citations, check the source supports the adjacent claim and verify live hyperlink targets in both exported formats. Keep filenames short without private identifiers. Do not claim an uninspected format was validated.

## Release check

Read as the intended decision maker. Can every question be located, every relevant gap explained and every material figure traced? Does the applicant actually hold the stated views? Check titles, dates, currency, contacts, declaration and attachments once more after all edits. Search for another person's details and unfinished prompts, including headers, footers, comments and file properties. Never flatten or alter signed source evidence.

Deliver only the appropriate final version for each recipient plus requested evidence. Keep any personal actions or source notes in the handoff. Preserve originals and delete only temporary working copies created for this task.
