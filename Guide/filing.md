# Client folders and Turnitin

[Watch the skill walkthrough](scenarios.gif) or [read one scenario at a time](scenarios.html).

For a new order, give Codex the client’s preferred folder name, document type, destination and requested extras. For example, “Start NP201 for Sample Student, UK SOP and research proposal.” The equivalent command is `uv run desk.py new NP201 sop --country UK --client "Sample Student" --also proposal`.

```text
Clients/
  SOP UK/
    Sample Student/
      Inputs/
      Output/
        <revision>/
          1-sop.docx
      Plagiarism and AI Check/
        To upload/
          <revision>/
            1-sop.docx
        Reports/
          <revision>/
            (put the downloaded report here)
  Research Proposal UK/
    Sample Student/
      Inputs/
      Output/
      Plagiarism and AI Check/
```

1. Put the client records in **Inputs**. All document types in the same order link to the same Cases/ID/input directory. A change through any of those folders changes the original case input. Keep Clients and Cases together. Never send the whole client folder.
2. After reading and checking the case, a successful review copies each review-marked Word document to its own **To upload** revision. Inspect the file for personal details and confirm permission before uploading it manually. Private notes and source records stay separate.
3. Save the downloaded Turnitin report under **Reports** with the same revision ID. The desk does not upload, read, score or change reports. A report is optional. If the reviewed text changes, use the new revision for a new check.
4. The final command also saves clean files in Output/Ready for approval/REVISION before payment or external delivery. After approvals and payment confirmation or waiver, release writes the clean document and any form text to **Output** under the matching revision. The combined public evidence file goes with the first document. Historical versions remain available. Use the approved revision ID when selecting files to deliver.

For an existing case or a name supplied later, use `uv run desk.py organize NP201 --client "Sample Student"`. This creates the folder layout for subsequent reviews and releases. Earlier deliveries stay in Cases. Reusing a name for a different case adds its ID to the folder name. Keep the same filing name within an order. The private case ID remains the command identifier.
