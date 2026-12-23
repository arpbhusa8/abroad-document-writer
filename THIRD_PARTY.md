# Included skills

The Codex plugin installs the workflow and the following local skill files together. The default study-abroad-writer skill selects its relevant references; the router creates the case checklist. The audited skill also includes its own Humanizer 5.0.2 reference and licence. Third-party skills have explicit invocation settings to keep them from taking over unrelated requests. Their licences are included in their respective folders.

| Skill | Source | Licence |
| --- | --- | --- |
| Humanizer 4.0.0 | [blader/humanizer](https://github.com/blader/humanizer) | MIT |
| Firecrawl, search and scrape | [firecrawl/skills](https://github.com/firecrawl/skills/tree/62553b444434279dff0954480192c6a59fe2cddc/skills/core) | ISC |
| Diagram Design 2.6.250 | [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design/tree/b64e49e51b14eeb2bdf085f1f5e15e650581abe8) | MIT and [third-party notices](.agents/skills/diagram-design/THIRD_PARTY_LICENSES.md) |
| i-have-adhd 0.5.0 | [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd/tree/658a9d0ff51e087300d864d8fa3569426337f997) | MIT |

These are packaged skill snapshots. No always-on hooks, global configuration or service credentials are installed. External CLI programs and service accounts are separate prerequisites. The three Firecrawl skills cover the public research workflow. Other specialist integrations referenced by upstream documentation are outside this bundle.
