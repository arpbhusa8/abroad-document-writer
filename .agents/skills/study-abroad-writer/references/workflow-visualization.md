# Team workflow visualization

Read only when the user asks for a diagram or team workflow documentation. Use the Obsidian plugin's JSON Canvas capability if available. The installed skill's five tasks, private record and actual scripts are the authoritative workflow; diagrams should follow those components.

## Create or update

1. Read SKILL.md and applicable referenced instructions. Map each step to its trigger, input, action, output and completion condition. Distinguish optional branches, required clarification and normal execution.
2. Create a native editable Obsidian .canvas for a high-level component map and another for input decisions when detail warrants it. Use unique 16-character hex IDs, explicit node sizes and valid arrow endpoints. Serialize JSON using a library.
3. Use a restrained visual palette, one focal decision per view, consistent node sizes, generous spacing and short labels. Give conditional paths distinct colors and readable headings. Split dense diagrams into overview and decision views. Use prose notes for detailed examples. Follow the direction of actual information flow and avoid crossings or overlapping labels.
4. Validate JSON, unique IDs, edge endpoints, file links and rectangle overlaps. Open the edited canvas and inspect legibility, connector paths, content clipping and links. If rendering is unavailable, disclose it. Keep applicant records and secrets outside the shared diagram.
5. Deliver the editable vault artifacts and a link from the home note.

## Sources and design principles

- [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) — JSON Canvas and Obsidian Markdown conventions.
- [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) — visual economy, semantic grouping, directional connectors and visual validation.
- [mattpocock/skills](https://github.com/mattpocock/skills) — writing-for-agents principles: ordered steps, conditional reference loading and explicit completion criteria.

These are adapted workflow principles. Normal applicant drafting does not require a new dependency or diagram application.

## Rendered team diagrams

The reusable local renderer `scripts/render_workflow.py` uses Diagram Design's installed `self_check.py`, `verify_geometry.py`, `export_svg.py`, `export_png.py` and `export_pdf.py`. It draws a custom navy/teal/amber editorial style with offline system fonts and produces self-contained HTML, standalone SVG, 2× PNG and vector PDF for each diagram. Presentation canvases embed the PNG and link to the team guide, editable node map and export files. The existing native node geometry is preserved in a separate editable canvas on the first render.

Run only for team documentation, with the relevant Obsidian vault and installed Diagram Design path. Example from the skill directory:

```sh
uv run --with playwright python scripts/render_workflow.py "/path/to/vault" --design-skill "/path/to/diagram-design"
```

Playwright and its Chromium browser are required for PNG/PDF rendering. If needed, install Chromium with `uv run --with playwright python -m playwright install chromium`. Do not run this optional rendering workflow on applicant records. Update the diagram definitions in the script if the five-task workflow changes. On each render run geometry checks, inspect the output images and verify Obsidian links. The HTML/SVG files are the editable graphical source; the native Canvas node map is maintained independently and should be synchronized when workflow semantics change.

## Category-specific workflows

`references/category-workflows.json` contains concise team-facing instructions for all 19 audited categories (including guidance-only categories). Each record specifies required inputs, country/document routing, rules, evidence reconciliation, composition, checks and final output. This is a documentation helper; current issuer requirements and the detailed country/document guides remain authoritative. When updating these summaries, reconcile against the matching reference files.

To regenerate all 19 category canvases, editable stages, index, and HTML/SVG/PNG/PDF exports:

```sh
uv run --with playwright python scripts/render_categories.py "/path/to/vault" --design-skill "/path/to/diagram-design"
```

The renderer reuses the workflow style and validates each diagram before exporting. The native canvas contains the rendered overview and the editable six-stage map. Review source paths and required inputs when changing the workflow.

## Master routing canvas

`references/routing.md` controls task 1 selection. The master renderer presents the 19 category links by Australian, other destination-specific and cross-country document groups. It provides a connected editable native map as well as a rendered reference poster. From the skill directory:

```sh
uv run --with playwright python scripts/render_master.py "/path/to/vault" --design-skill "/path/to/diagram-design"
```

Regenerate when the routing rules or category list change. Verify that all 19 destinations resolve and that each is a direct alternative from its group.
