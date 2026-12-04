<p align="center">
  <img src="assets/star-chart.jpg" alt="Atlas Mapper's chart of the thirteen design skill repositories behind Design Atlas, drawn as an old celestial map: the sources as great stars on the rim, fifty three concepts as small stars between them, red where nearly every source speaks of the concept" width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2a2018?style=flat" alt="MIT" /></a>
  &nbsp;
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-1.2.0-9a2a1c?style=flat" alt="Version 1.2.0" /></a>
  &nbsp;
  <img src="https://img.shields.io/badge/python-standard%20library-2a2018?style=flat" alt="Standard library Python" />
</p>

**Atlas Mapper** charts what many knowledge sources say about the same things. Give it skills, documentation, playbooks, notes, exported chats, memory files or ai-blueprint files, and it shows which concepts they share, what only one of them knows, what nobody covers, and where two of them contradict each other. Then Claude uses that chart to build one knowledge base in which every concept has one owner and one answer.

The chart above is real. It is the map of the thirteen design skill repositories behind [Design Atlas](https://github.com/Swarno1996/Design-Atlas), plotted from 17,856 lines. Eight came first; Hallmark, unslop, hairline, 21st MCP and Astryx joined later, and the map was drawn again with the same 53 concepts so every source sits on one chart.

## Why a chart first

Load several sources that cover the same ground and an AI blends them. Rules repeat, some contradict, and whichever was read last tends to win. Nobody can see the structure, so nobody can fix it. A chart makes it visible before anything is merged:

- **Overlap:** which concepts several sources cover, and how heavily.
- **Unique contributions:** what only one source knows, which is the part most easily lost.
- **Gaps:** concepts nobody covers.
- **Tensions:** lines where one source says always and another says never about the same thing.

<p align="center">
  <img src="assets/survey.jpg" alt="Plate II, the survey: four stations on a red route, discover, map, validate and merge" width="100%" />
</p>

## What you get

`map` writes four files. The one you open first is `atlas.html`, a chart you can read with a pointer or a keyboard: choose any star to see the lines in each source that tie it to the others. It follows your system's light or dark setting.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/chart-dark.jpg" />
    <img src="assets/chart-light.jpg" alt="The interactive chart with one concept selected: its routes to every source drawn in red, and the quoted lines behind it listed beside the chart" width="100%" />
  </picture>
</p>

| File | What it holds |
|---|---|
| `atlas.html` | the chart; choose a star to read what ties it to the others |
| `overlap.md` | the concept by source matrix, unique contributions, gaps |
| `tensions.md` | candidate contradictions, with both lines quoted |
| `atlas.json` | the graph data, for anything else you want to draw |

## Install

**As a Claude skill**

Claude Code:

```bash
git clone https://github.com/Swarno1996/Atlas-Mapper ~/.claude/skills/atlas-mapper
```

Claude.ai and the Claude apps: download this repo as a ZIP and upload it under Settings, Capabilities, Skills.

Then ask Claude things like "map these three skill repos and show me where they overlap", "combine these guides into one knowledge base", or "merge my teammate's blueprint into mine".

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

# II. draw the chart
python3 scripts/atlas.py map docs=./docs handbook=./handbook --concepts concepts.json --out atlas
```

A concept file lists keywords per concept; prefix one with `re:` for a regular expression:

```json
{"concepts": {"deployment": ["deploy", "release", "rollback", "re:ci/?cd"]}}
```

## Blueprints

An ai-blueprint file holds what an AI assistant learned with you across a whole account: procedures, solved problems, decisions, standing rules, tools, each as a content addressed node. A handoff pill moves one chat; a blueprint moves an account. Atlas Mapper charts, checks and merges them:

```bash
python3 scripts/atlas.py map work.blueprint.json personal.blueprint.json --out atlas   # domains become concepts
python3 scripts/atlas.py validate work.blueprint.json            # III. ids, edges, fields; --fix out.json recomputes ids
python3 scripts/atlas.py scan work.blueprint.json                #      emails, phones, keys, IBANs, hidden characters
python3 scripts/atlas.py merge base.blueprint.json incoming.blueprint.json --plan plan.md --write merged.json   # IV.
```

Merges only add. Identical knowledge is skipped, new knowledge arrives with its provenance, a conflicting version is kept beside the current one for you to decide, and nothing in the base is removed. Format details: `references/blueprint.md`.

## Examples

- `examples/design-skills/`: the chart of the thirteen design skill repos behind Design Atlas. Open `atlas.html`.
- `examples/team-a.blueprint.json` and `team-b.blueprint.json`: two small blueprints, charted in `examples/blueprints/`. Run `merge` on them to see an identical node, a conflict, a new node and a possible duplicate.

## Limits

- Tagging is by keyword and regular expression, not by meaning. Counts show where a topic is discussed, not how well. A good concept list matters more than anything else, and that is the step Claude does for you.
- Tensions are pattern matches. Read both lines before calling it a contradiction.
- Markdown, text and blueprint files only. Files over 2 MB are skipped.

## Files

```
SKILL.md                    instructions for Claude
scripts/atlas.py            the tool: discover, map, validate, scan, merge
scripts/atlas_template.html the chart page
references/unify.md         turning a chart into one knowledge base
references/blueprint.md     blueprint format, mapping, merging, privacy
templates/                  example concept file
examples/                   the design skills chart, example blueprints
assets/                     the plates in this README, and the Python that draws them
```

## License

MIT. The example chart in `examples/design-skills/` quotes short lines from the mapped repos, which keep their own MIT and Apache 2.0 licenses; see `examples/README.md`. The plates and the chart are set in IM Fell English, digitised by Igino Marini, under the SIL Open Font License.
