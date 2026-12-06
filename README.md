<p align="center">
  <img src="assets/star-chart.jpg" alt="Atlas Mapper's chart of a skill library of twenty two skills, drawn as an old celestial map: each skill a great star on the rim, grouped into nine families under watercolour washes (visual design, office documents, building with Claude, writing and editing, web apps and testing, learning Claude, generative art, checking answers, video), with thirty eight concepts as small stars between them" width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2a2018?style=flat" alt="MIT" /></a>
  &nbsp;
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-1.3.0-9a2a1c?style=flat" alt="Version 1.3.0" /></a>
  &nbsp;
  <img src="https://img.shields.io/badge/python-standard%20library-2a2018?style=flat" alt="Standard library Python" />
</p>

**Atlas Mapper** maps any set of knowledge sources onto shared concepts: skills of any kind (design, video, writing, documents, code), documentation, playbooks, notes, exported chats, memory files or ai-blueprint files. From one pass it draws a chart of what the sources share and where they disagree, groups them into a skill tree that shows which ones work together, and writes an index Claude can ask instead of reading whole sources, so a task loads only the lines it needs.

The chart above is real. It maps a public skill library of twenty two skills: eighteen from [anthropics/skills](https://github.com/anthropics/skills) and four from [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) (video, copywriting, copy editing, image). Atlas Mapper read 14,872 lines, tagged them with 38 concepts and found nine families on its own. The family names on the chart were given afterwards, by reading `tree.md`.

## Why map first

Load several sources that cover the same ground and an AI blends them. Rules repeat, some contradict, whichever was read last tends to win, and every source costs context whether the task needs it or not. A map makes the structure visible before anything is loaded or merged:

- **Overlap:** which concepts several sources cover, and how heavily.
- **Unique contributions:** what only one source knows, which is the part most easily lost.
- **Gaps:** concepts nobody covers.
- **Tensions:** lines where one source says always and another says never about the same thing.
- **Families:** which sources belong together, which work with which, and where a task passes from one family to another.
- **Cost:** how much each source weighs, so the index can hand over a few hundred tokens instead of a whole skill.

<p align="center">
  <img src="assets/survey.jpg" alt="Plate II, the survey: four stations on a red route, discover, map, query and merge" width="100%" />
</p>

## What you get

`map` writes six files. The one you open first is `atlas.html`, a chart you can read with a pointer or a keyboard: choose any star to see the lines in each source that tie it to the others, or choose a family to see its members. It follows your system's light or dark setting.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/chart-dark.jpg" />
    <img src="assets/chart-light.jpg" alt="The interactive chart of the skill library with the concept typography fonts selected: its routes run in red to the visual design family and to the office document skills, and the families are listed beside the chart" width="100%" />
  </picture>
</p>

| File | What it holds |
|---|---|
| `atlas.html` | the chart; families as washes on the rim; choose a star or a family |
| `tree.md` | the skill tree: families, what each source works with, bridges between families |
| `index.json` | every line with its file, line number and concepts, for `query` |
| `overlap.md` | the concept by source matrix, unique contributions, gaps |
| `tensions.md` | candidate contradictions, with both lines quoted |
| `atlas.json` | the graph data, for anything else you want to draw |

## Skills that work together

`tree.md` groups sources by what they speak of, then says which sources sit closest to each one and through which concepts. From the example:

| source | works with (through) |
|---|---|
| pptx | docx (office documents, scripts cli); pdf (office documents, images graphics); canvas-design (layout composition, images graphics) |
| theme-factory | brand-guidelines (color palette, themes brand); canvas-design (color palette, typography fonts); pptx (office documents, color palette) |
| copywriting | copy-editing (audience, editing); frontend-design (headlines messaging, audience); internal-comms (tone voice, audience) |
| video | image (api integration, browser testing); slack-gif-creator (animation motion, size limits); copywriting (headlines messaging, editing) |

Read it as a routing table. A deck in a brand's colours needs pptx with theme-factory; a launch video needs video with copywriting for the script. The bridges list says where one family hands over to another: the visual family meets the office documents through typography and colour, and the office documents meet the building family through scripts and file conversion.

## Spend fewer tokens

`query` answers from `index.json`. It finds the concepts and words in a question, ranks the sources by their best lines, and returns only those lines with file and line number, inside a token budget. Claude reads that instead of a whole skill, and opens a file only where it needs more.

```
$ python3 scripts/atlas.py query examples/skill-library "tighten a landing page headline" --budget 600
question: tighten a landing page headline
concepts: editing, headlines-messaging
sources that speak most of this: copywriting (36), copy-editing (24), claude-api (22), video (20), frontend-design (19)

copywriting/SKILL.md:3  description: "When the user wants to write or rewrite page copy (homepage, landing, pricing, feature), or asks which headline, promise, or message to lead with.
copywriting/SKILL.md:50  | **C. Point edit** | "Fix this headline," "tighten this paragraph" | Change only what was asked, plus the minimum needed around it to make it fit. Return the rest untouched |
copy-editing/references/checklist.md:13  | **C. Point edit** | "Fix this headline," "is this sentence OK?", "tighten paragraph two" | Skip the sweeps. Use point-edit mode below |
copywriting/references/copy-frameworks.md:354  A fast gut-check for any headline or benefit line. Mentally prefix it with **"Now you can…"**. If the result is both **compelling** and **true**, the line is doing its job. If it reads as vague, obvious, or a stretch, rewrite it.
(four more lines)

returned about 576 tokens in 8 lines. Reading every mapped source whole would be about 598120 tokens; reading only copywriting whole, about 13970.
```

Measured on the example, with a budget of 600 tokens (estimated at four characters a token):

| question | skill it points to | tokens returned | that skill read whole |
|---|---|---|---|
| how should I style captions in a product video | video | 540 | 12,674 |
| tighten a landing page headline | copywriting | 576 | 13,970 |
| write tool descriptions for an MCP server | claude-api, mcp-builder | 548 | 461,748 (claude-api) |
| fonts and colours for a slide deck | theme-factory, pptx | 584 | 2,110 (theme-factory) |

The saving is large when the answer sits inside a long skill and small when the skill is short anyway; theme-factory is cheap to read whole. Matching is by concept and keyword, so a question in words the sources never use finds little: add a concept and map again. The same works on memory files and blueprints, so an assistant can pull the few remembered facts a task needs instead of loading them all.

## Install

**As a Claude skill**

Claude Code:

```bash
git clone https://github.com/Swarno1996/Atlas-Mapper ~/.claude/skills/atlas-mapper
```

Claude.ai and the Claude apps: download this repo as a ZIP and upload it under Settings, Capabilities, Skills.

Then ask Claude things like "map my skills folder and tell me which ones work together", "which of my skills should I load for a product video", "combine these guides into one knowledge base", or "merge my teammate's blueprint into mine".

**As a command line tool**

Python 3.8 or newer. Nothing to install.

```bash
python3 scripts/atlas.py --help
```

## Command line

```bash
# I. propose a concept list from your sources (label=path, folders or files)
python3 scripts/atlas.py discover docs=./docs handbook=./handbook --out concepts.json

# edit concepts.json: merge synonyms, rename, add the words each topic is written with

# II. draw the chart, the skill tree and the index
python3 scripts/atlas.py map docs=./docs handbook=./handbook --concepts concepts.json --out atlas

# III. ask the index instead of reading the sources
python3 scripts/atlas.py query atlas "how do we roll back a release" --budget 1500
```

A concept file lists keywords per concept; prefix one with `re:` for a regular expression:

```json
{"concepts": {"deployment": ["deploy", "release", "rollback", "re:ci/?cd"]}}
```

License files (`LICENSE`, `NOTICE`, font `OFL` files) and `requirements.txt` are skipped, so their wording never counts as content. `--family-threshold` (default 0.2) sets how alike two sources must be to share a family.

## Blueprints

An ai-blueprint file holds what an AI assistant learned with you across a whole account: procedures, solved problems, decisions, standing rules, tools, each as a content addressed node. A handoff pill moves one chat; a blueprint moves an account. Atlas Mapper charts, checks and merges them:

```bash
python3 scripts/atlas.py map work.blueprint.json personal.blueprint.json --out atlas   # domains become concepts
python3 scripts/atlas.py validate work.blueprint.json            # ids, edges, fields; --fix out.json recomputes ids
python3 scripts/atlas.py scan work.blueprint.json                # emails, phones, keys, IBANs, hidden characters
python3 scripts/atlas.py merge base.blueprint.json incoming.blueprint.json --plan plan.md --write merged.json   # IV.
```

Merges only add. Identical knowledge is skipped, new knowledge arrives with its provenance, a conflicting version is kept beside the current one for you to decide, and nothing in the base is removed. Format details: `references/blueprint.md`.

## Examples

- `examples/skill-library/`: the twenty two skill library on the chart above. Open `atlas.html`, read `tree.md`, or run `query` on it.
- `examples/team-a.blueprint.json` and `team-b.blueprint.json`: two small blueprints, charted in `examples/blueprints/`. Run `merge` on them to see an identical node, a conflict, a new node and a possible duplicate.

Atlas Mapper was also used to build [Design Atlas](https://github.com/Swarno1996/Design-Atlas): the map of its thirteen design sources lives in that repo.

## Limits

- Tagging is by keyword and regular expression, not by meaning. Counts show where a topic is discussed, not how well. A good concept list matters more than anything else, and that is the step Claude does for you.
- Families come from those counts. They are a starting point; read `tree.md` and name or regroup them yourself.
- Tensions are pattern matches. Read both lines before calling it a contradiction.
- Token figures are estimates at four characters a token.
- Markdown, text and blueprint files only. Files over 2 MB are skipped.

## Files

```
SKILL.md                    instructions for Claude
scripts/atlas.py            the tool: discover, map, query, validate, scan, merge
scripts/atlas_template.html the chart page
references/unify.md         turning a chart into one knowledge base
references/blueprint.md     blueprint format, mapping, merging, privacy
templates/                  example concept file
examples/                   the skill library map, example blueprints
assets/                     the plates in this README, and the Python that draws them
```

## License

MIT. The example in `examples/skill-library/` holds lines from the mapped skills, which keep their own licenses: Apache 2.0 for anthropics/skills and MIT for coreyhaines31/marketingskills; copies are in `examples/licenses/` and details in `examples/README.md`. The plates and the chart are set in IM Fell English, digitised by Igino Marini, under the SIL Open Font License.
