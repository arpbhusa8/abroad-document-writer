---
name: stealth-humanizer
description: "Suggest local academic phrasing changes with StealthHumanizer for permitted editing."
---

Run the desk command `suggest ID` after saving the current permitted edits in case.json. It runs the bundled academic phrase rules offline with Node.js and prints changed parts only. D1.2 means document 1, part 2.

Review each suggestion in context. Reject changes to meaning, claims, register, names, quotations, evidence or uncertainty. Apply only useful edits to case.json. Leave the baseline intact. Skip restricted work. Never send drafts to an external service.
