# Included skills

The Codex plugin installs the workflow and the following local skill files together. The router selects specialists as needed. Third-party skills have explicit invocation settings to keep them from taking over unrelated requests. Their licences are included in their respective folders.

| Skill | Source | Licence |
| --- | --- | --- |
| Caveman | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman/tree/c5fea1e0b4f1a619f1c92f0ca5faa78d746bff97/plugins/caveman/skills/caveman) | Apache-2.0, [notices](.agents/skills/caveman/NOTICE) |
| AIGC Reduce | [xiaofenggan01/aigc-reduce](https://github.com/xiaofenggan01/aigc-reduce/tree/40e0d2d080dd0e7998bbb7275c370e27a37f598e) | MIT |
| Rephrasy humanize-ai-text | [rephrasyai/rephrasy-skills](https://github.com/rephrasyai/rephrasy-skills/tree/1cad9f40bcee899bf8985925fe1dd3b8c2305e00/skills/humanize-ai-text) | MIT |
| StealthHumanizer academic phrase rules | [rudra496/StealthHumanizer](https://github.com/rudra496/StealthHumanizer/blob/6f146dee43255f300b2ae7b572576fff406bcbab/lib/local-humanizer.ts) | MIT |
| Humanizer 4.0.0 | [blader/humanizer](https://github.com/blader/humanizer) | MIT |
| Firecrawl, search and scrape | [firecrawl/skills](https://github.com/firecrawl/skills/tree/62553b444434279dff0954480192c6a59fe2cddc/skills/core) | ISC |
| Diagram Design 2.6.250 | [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design/tree/b64e49e51b14eeb2bdf085f1f5e15e650581abe8) | MIT and [third-party notices](.agents/skills/diagram-design/THIRD_PARTY_LICENSES.md) |
| i-have-adhd 0.5.0 | [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd/tree/658a9d0ff51e087300d864d8fa3569426337f997) | MIT |

Caveman is adapted for concise internal status updates. This version excludes persistent session overrides, runtime hooks, cloud services and compression of user materials.

Rephrasy's self-contained skill is adapted for student authorship and factual accuracy. The StealthHumanizer adapter uses the local engine's academic phrase rules and deterministic selection in JavaScript. It omits automatic claim changes, random postprocessing, the web app and remote providers. Neither integration requires an API key.

These are packaged skill snapshots. No always-on hooks, global configuration or service credentials are installed. External CLI programs and service accounts are separate prerequisites. The three Firecrawl skills cover the public research workflow. Other specialist integrations referenced by upstream documentation are outside this bundle.
