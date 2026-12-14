# Student writing desk

When the user asks for a new GS, SOP, partner letter, evidence pack or revision, follow Guide/workflow.md. Use the named case only. If no case ID is given, choose an unused neutral ID and tell the user. Do not use other cases, the historical DOCX or demo text as student facts. Keep private material out of public research. Use the Humanizer skill for permitted edits. Never assume authorisation, applicant approval or payment. Leave outputs in review until confirmed. Do not send, submit or sign anything from this workflow.

For every student writing, research, form, evidence, interview or revision job in this workspace, first read .agents/skills/sop-router/SKILL.md. Use the current request and source instructions to choose the document kinds and flags in Guide/skills.md. Run uv run desk.py route ID after intake and whenever scope changes. Read and apply the selected skills in its output before drafting or reviewing. If a skill is invoked directly, run the same routing step to include any linked checks. Do not apply case workflows to software maintenance tasks.

Follow Guide/filing.md for document orders. When the client's chosen name is known, pass --client "Name" to new, or use organize for an existing unfiled case. Never infer a name from another case. Keep reports outside Inputs. Turnitin uploads and report downloads are manual.
