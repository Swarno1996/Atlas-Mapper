# Blueprint mode

An ai-blueprint file carries what an assistant learned with a user across a whole account: procedures, solved problems, tool limits, decisions, standing rules, facts, capabilities and open threads, as nodes in one JSON object with edges and a ledger. A handoff pill moves one chat; a blueprint moves an account. Atlas Mapper maps, checks and merges blueprints.

## Format essentials

```json
{
  "format": "ai-blueprint", "version": "1.0",
  "id": "bp_<label>_<yyyymmdd>", "created": "<ISO UTC>", "title": "...",
  "source": {"system": "claude.ai", "account_label": "work", "surfaces": ["memory", "past_chats"]},
  "scope": {"included": [], "excluded": [], "gaps": []},
  "nodes": [{"id": "k_<12 hex>", "kind": "procedure", "domain": "gtm/n8n", "title": "...", "body": "...",
             "confidence": "stated|observed|derived", "sensitivity": "personal|internal|public",
             "provenance": [{"type": "memory|chat|session|import", "ref": "...", "date": "YYYY-MM"}]}],
  "edges": [{"from": "k_...", "to": "k_...", "rel": "uses|part_of|fixes|depends_on|refines|contradicts|replaces|related"}],
  "ledger": [{"seq": 1, "at": "<ISO>", "op": "add|amend|retire|merge", "node": "k_...", "note": "..."}],
  "attachments": [{"name": "SKILL.md", "node": "k_...", "content": "..."}]
}
```

Kinds: procedure, casebook, environment, decision, directive, fact, tool, connector, skill, repo, glossary, open_thread.

Node id: `"k_" + sha1(kind + "|" + norm(domain) + "|" + norm(title))[:12]`, where norm lowercases, replaces every run of non alphanumerics with one space and trims. The same knowledge gets the same id on any account, which is what makes merges additive. Never type ids by hand; `atlas.py validate --fix` computes them.

A blueprint can also travel as `<label>.blueprint.md`: readable sections followed by the JSON in a fenced block tagged `json blueprint`. Atlas Mapper reads both.

## Map before you build a blueprint

Account knowledge is scattered: memory files, past chats, skills, project notes. Mapping it first shows duplicates and stale facts before they are packaged.

1. Gather the reachable text into a working folder, one subfolder per surface (for example `memory/`, `chats/`, `skills/`). Leave out anything the user marks personal.
2. `atlas.py discover memory chats skills --out concepts.json`, refine the concepts, then `atlas.py map memory=... chats=... skills=... --concepts concepts.json`.
3. Use `overlap.md` to find knowledge stated in several places (one node, several provenance entries) and `tensions.md` to find facts that changed over time (record as `amend` or `retire` in the ledger, not as two current nodes).
4. Build the blueprint with the ai-blueprint skill, then `validate` and `scan` it.

## Compare blueprints

`atlas.py map work.blueprint.json personal.blueprint.json teammate.blueprint.json --out atlas`

Each node's domain becomes a concept. `overlap.md` shows which domains each account covers, what only one of them knows (worth transferring), and gaps. `tensions.md` flags nodes where one account says always and another says never on the same topic.

## Merge

`atlas.py merge base.blueprint.json incoming.blueprint.json --plan plan.md --write merged.json`

| Case | Result |
|---|---|
| id not in base | added, with an `import` provenance entry and a ledger `add` |
| same id, same body | skipped |
| same id, different body | base stays current; incoming kept under `conflicts` with its source label; ledger `merge` entry |
| different id, very similar title in the same domain | added, and listed as a possible duplicate for review |

Edges and attachments come along when both ends exist. Nothing in the base is changed or removed.

Show the plan to the user (counts, conflicts, possible duplicates) and get one confirmation before writing. Then `validate` the merged file.

## Privacy

- Default to excluding `personal` nodes when sharing.
- Never put credentials, tokens, account numbers, ID numbers, phone numbers or email addresses into nodes.
- Run `atlas.py scan` on every file before it leaves the account and report the result. A finding means remove and scan again.
