# Examples

## skill-library/

A map of twenty two public skills that cover different kinds of work: visual design, office documents, building with Claude, writing, web apps and testing, generative art, video, and more. Generated with `skill-library.concepts.json`:

```bash
A=<anthropics/skills>/skills; M=<marketingskills>/skills
python3 scripts/atlas.py map \
  academy-guide=$A/academy-guide algorithmic-art=$A/algorithmic-art brand-guidelines=$A/brand-guidelines \
  canvas-design=$A/canvas-design claude-api=$A/claude-api discernment-nudge=$A/discernment-nudge \
  docx=$A/docx frontend-design=$A/frontend-design internal-comms=$A/internal-comms \
  mcp-builder=$A/mcp-builder pdf=$A/pdf pptx=$A/pptx skill-creator=$A/skill-creator \
  slack-gif-creator=$A/slack-gif-creator theme-factory=$A/theme-factory \
  web-artifacts-builder=$A/web-artifacts-builder webapp-testing=$A/webapp-testing xlsx=$A/xlsx \
  video=$M/video copywriting=$M/copywriting copy-editing=$M/copy-editing image=$M/image \
  --concepts examples/skill-library.concepts.json --out examples/skill-library --tensions 25
```

Then try:

```bash
python3 scripts/atlas.py query examples/skill-library "how should I style captions in a product video" --budget 600
```

Sources, as of 6 December 2026:

- [anthropics/skills](https://github.com/anthropics/skills) at commit `e4bb5d9`, eighteen skills, Apache 2.0 (`licenses/anthropics-skills.Apache-2.0.txt`). doc-coauthoring is left out because it carries no license file.
- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) at commit `7f27586`, four skills (video, copywriting, copy-editing, image), MIT, Copyright (c) 2025 Corey Haines (`licenses/marketingskills.MIT.txt`).

`index.json`, `atlas.html` and `tensions.md` hold lines from those skills, extracted unchanged and split one per line, to show the tool's output. They stay under their own licenses. Family names in the README plate were given by reading `tree.md`; the tool names families only by their strongest concepts.

## Blueprints

`team-a.blueprint.json` and `team-b.blueprint.json` are invented examples. Their map is in `blueprints/`. Try:

```bash
python3 scripts/atlas.py merge examples/team-a.blueprint.json examples/team-b.blueprint.json
```

It shows one identical node (skipped), one conflict (two deploy procedures), new nodes, and a possible duplicate (two font rules that also contradict each other, which `tensions.md` catches).
