# Examples

## design-skills/

The chart of eight design skill repos, generated with `design-skills.concepts.json`:

```bash
python3 scripts/atlas.py map anthropic=<anthropics/skills>/skills/frontend-design \
  interface-design=<interface-design>/.claude/skills/interface-design \
  taste=<taste-skill>/skills/taste-skill impeccable=<impeccable>/.claude/skills/impeccable \
  emil=<emilkowalski/skills>/skills uiux=<ui-ux-pro-max-skill>/.claude/skills/ui-ux-pro-max \
  vercel=<vercel-labs/agent-skills>/skills/web-design-guidelines \
  playwright=<microsoft/playwright>/packages/playwright-core/src/tools/skills \
  --concepts examples/design-skills.concepts.json --out examples/design-skills --tensions 25
```

Snapshot of 28 November 2026. The sample lines in `atlas.html` and `tensions.md` are short quotes from those repos, used to show the tool's output, under their own licenses: anthropics/skills (Apache 2.0), Dammyjay93/interface-design (MIT), Leonxlnx/taste-skill (MIT), pbakaus/impeccable (Apache 2.0), emilkowalski/skills (MIT), nextlevelbuilder/ui-ux-pro-max-skill (MIT), vercel-labs/agent-skills (MIT), microsoft/playwright (Apache 2.0).

## Blueprints

`team-a.blueprint.json` and `team-b.blueprint.json` are invented examples. Their map is in `blueprints/`. Try:

```bash
python3 scripts/atlas.py merge examples/team-a.blueprint.json examples/team-b.blueprint.json
```

It shows one identical node (skipped), one conflict (two deploy procedures), new nodes, and a possible duplicate (two font rules that also contradict each other, which `tensions.md` catches).
