---
name: sop-voice
description: "Review permitted student writing with Humanizer, Rephrasy and StealthHumanizer while preserving facts."
---

# Voice

Only edit when assistance is explicitly set to "editing permitted" and the recipient allows it. Skip Common App personal essays, UCAS, outlines, evidence, funding tables and all original-only or coaching-only work. Keep coaching private. Never upload drafts or promise a detector result.

1. Read Guide/voice.md and the student's available language samples. Save the verified draft once with before-edit ID. Keep this baseline until a genuine source change.
2. Invoke Humanizer in embedded mode. Keep plain first person, the applicant's technical vocabulary and the scope of their responsibilities.
3. Apply Rephrasy's bundled humanize-ai-text skill to remove filler and repeated phrasing. Use only supplied experiences. Save the edits in case.json.
4. Follow the bundled stealth-humanizer skill. Run suggest ID and review StealthHumanizer's local alternatives. Accept only changes that sound like the student and preserve meaning. Save accepted changes in case.json.
5. Run final ID for the bundled aigc-reduce English checks. Inspect working/edit-audit.json. Compare claims, names, official titles, dates, figures, quotations, tense and uncertainty against the baseline. Restore lost facts and recheck.
