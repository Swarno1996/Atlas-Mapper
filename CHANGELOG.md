# Changelog

## 1.3.0, 6 December 2026

- `query`: answers a question from the map, returning only the lines it needs with file and line, inside a token budget, and says what reading the top source whole would cost.
- `map` also writes `tree.md` (families of sources, what each works with, bridges between families) and `index.json` (every line with file, line number and concepts).
- `atlas.html`: sources grouped by family, each family under its own wash on the rim, a families list beside the chart; the red star key shows only when a concept is shared by nearly every source.
- License files, font OFL files and `requirements.txt` are no longer read as content.
- The example is now a mixed library of twenty two public skills (documents, visual design, video, writing, building, testing). The design skills map moved to the Design Atlas repo, where it belongs.
- README and plates redrawn around the new example.

## 1.2.0, 4 December 2026

- The design skills example now covers all thirteen repos behind Design Atlas: Hallmark, unslop, hairline, 21st MCP and Astryx joined the first eight. Same 53 concepts, 17,856 lines, 438 links.
- `atlas.html`: source names sit outside the rim, so charts with many sources stay readable; concept names that would run under a source star are left to the detail panel.
- README plates redrawn from the new map.

## 1.1.0, 28 November 2026

- `atlas.html` redrawn as a chart: sources as great stars on the rim, concepts drawn toward the sources that speak of them most, a fixed and repeatable layout instead of a force simulation, keyboard access, and a night chart in dark mode.
- The design skills example now covers eight repos, Playwright included, with 53 concepts.
- README plates drawn from the tool's own output; their source is in `assets/source/`.

## 1.0.0, 26 November 2026

- discover, map, validate, scan and merge commands.
- Overlap matrix with unique contributions and gaps; tension candidates; interactive graph.
- Reads markdown, text, `*.blueprint.json` and `*.blueprint.md`.
- Additive blueprint merge with conflicts kept for review and possible duplicate detection.
- Examples: the seven design skills map behind Design Atlas, and two example blueprints.
