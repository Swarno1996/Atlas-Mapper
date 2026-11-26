# Atlas Mapper

A Claude skill and a small Python tool that map many knowledge sources onto shared concepts, so you can see what overlaps, what each source uniquely adds, what is missing, and where sources contradict each other. Then it helps you build one clean knowledge base from them, or merge account level AI blueprints.

It was built to combine seven design skill repos into one ([Design Atlas](https://github.com/Swarno1996/Design-Atlas)) and works for any kind of knowledge: skills, documentation, playbooks, notes, exported memory, and [ai-blueprint](#blueprints) files.

## Why

When you load several skills or documents that cover the same topics, an AI blends them. Rules repeat, some contradict, and whichever was read last tends to win. A map makes the structure visible before anything is merged:

- **Overlap:** which concepts several sources cover, and how heavily.
- **Unique contributions:** what only one source knows.
- **Gaps:** concepts nobody covers.
- **Tensions:** lines where one source says always and another says never on the same topic.

## Install

**As a Claude skill**

Claude Code:

```bash
git clone https://github.com/Swarno1996/Atlas-Mapper ~/.claude/skills/atlas-mapper
```

Claude.ai and the Claude apps: download this repo as a ZIP and upload it under Settings, Capabilities, Skills.

Then ask Claude things like "map these three skill repos and show me where they overlap", "combine these guides into one knowledge base", or "merge my teammate's blueprint into mine".

**As a command line tool**

Python 3.8 or newer, no dependencies.

```bash
python3 scripts/atlas.py --help
```

## Command line

```bash
# 1. propose a concept list from your sources (label=path, folders or files)
python3 scripts/atlas.py discover docs=./docs handbook=./handbook --out concepts.json

# 2. edit concepts.json: merge synonyms, rename, add keywords (see templates/)

# 3. build the map
python3 scripts/atlas.py map docs=./docs handbook=./handbook --concepts concepts.json --out atlas
#    atlas/overlap.md    concept by source matrix, unique contributions, gaps
#    atlas/tensions.md   candidate contradictions to review
#    atlas/atlas.html    interactive graph, open in any browser
#    atlas/atlas.json    graph data
```

Concept files list keywords per concept; prefix a keyword with `re:` to use a regular expression:

```json
{"concepts": {"deployment": ["deploy", "release", "rollback", "re:ci/?cd"]}}
```

## Blueprints

An ai-blueprint file holds what an AI assistant learned with you across a whole account (procedures, solved problems, decisions, standing rules, tools) as content addressed nodes. A handoff pill moves one chat; a blueprint moves an account. Atlas Mapper maps, checks and merges them:

```bash
python3 scripts/atlas.py map work.blueprint.json personal.blueprint.json --out atlas   # domains become concepts
python3 scripts/atlas.py validate work.blueprint.json            # ids, edges, fields; --fix out.json recomputes ids
python3 scripts/atlas.py scan work.blueprint.json                # emails, phones, keys, IBANs, hidden characters
python3 scripts/atlas.py merge base.blueprint.json incoming.blueprint.json --plan plan.md --write merged.json
```

Merges are additive: identical knowledge is skipped, new knowledge is added with provenance, conflicting versions are kept beside the current one for review, and nothing in the base is removed. Format details: `references/blueprint.md`.

## Examples

- `examples/design-skills/`: the map of seven design skill repos that Design Atlas was built from (45 concepts, all shared by every repo). Open `atlas.html`.
- `examples/team-a.blueprint.json` and `team-b.blueprint.json`: two small blueprints, with their map in `examples/blueprints/`. Try `merge` on them to see an identical node, a conflict, a new node and a possible duplicate.

## Limits

- Tagging is by keyword and regular expression, not meaning. Counts show where a topic is discussed, not how well. A good concept list matters more than anything else; that is the step Claude does for you.
- Tensions are pattern matches. Read both lines before calling it a contradiction.
- Markdown, text and blueprint files only. Files over 2 MB are skipped.

## Files

```
SKILL.md                    instructions for Claude
scripts/atlas.py            the tool: discover, map, validate, scan, merge
scripts/atlas_template.html graph page template
references/unify.md         method for turning a map into one knowledge base
references/blueprint.md     blueprint format, mapping, merging, privacy
templates/                  example concept file
examples/                   design skills map, example blueprints
```

## License

MIT. The example map in `examples/design-skills/` quotes short lines from the mapped repos, which are under their own MIT and Apache 2.0 licenses; see `examples/README.md`.
