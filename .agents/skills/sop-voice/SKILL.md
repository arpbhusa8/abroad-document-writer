---
name: sop-voice
description: "Review permitted student writing with Humanizer, Rephrasy and StealthHumanizer while preserving facts."
---

# Voice

Require "editing permitted" and recipient permission. Skip Common App, UCAS, outlines, evidence, funding tables and restricted work. Keep coaching private. Never upload drafts or promise detector results.

1. Read Guide/voice.md and available samples. Save before-edit ID once per verified baseline.
2. Use Humanizer in embedded mode. Preserve first person, technical vocabulary and actual responsibility.
3. Apply Rephrasy humanize-ai-text to cut repetition. Save case.json.
4. Run stealth-humanizer via suggest ID. Save only faithful, natural edits.
5. Run final ID for aigc-reduce. Check working/edit-audit.json against the baseline for claims, names, titles, dates, figures, quotes, tense and uncertainty. Restore losses and recheck.
