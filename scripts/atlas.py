#!/usr/bin/env python3
"""Atlas Mapper: map any set of knowledge sources onto shared concepts.

Sources can be folders or files: markdown or text (skills, docs, notes,
exported chats, memory files) and ai-blueprint files (*.blueprint.json, or
*.blueprint.md with a fenced json blueprint block).

Commands
  discover  propose a starting concept list from the sources
  map       tag every rule-sized line with concepts; write the atlas
            (atlas.json, overlap.md, tensions.md, tree.md, index.json,
            atlas.html)
  query     answer from the map: the lines a task needs, with file and
            line, inside a token budget, instead of reading whole sources
  validate  check an ai-blueprint file: ids, edges, required fields
  scan      look for emails, phone numbers, keys and hidden characters
  merge     plan an additive merge of one blueprint into another

Examples
  python3 atlas.py discover src/a src/b --out concepts.json
  python3 atlas.py map docs=src/a handbook=src/b --concepts concepts.json --out atlas
  python3 atlas.py map work.blueprint.json personal.blueprint.json --out atlas
  python3 atlas.py query atlas "captions for a product video" --budget 1500
  python3 atlas.py validate work.blueprint.json
  python3 atlas.py merge base.blueprint.json incoming.blueprint.json --plan plan.md --write merged.json

Standard library only. Python 3.8 or newer.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

TEXT_EXT = (".md", ".markdown", ".txt", ".rst", ".mdx")
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
MAX_BYTES = 2_000_000
SKIP_FILES = re.compile(r"^(\w+[-_])?(license|licence|copying|notice|notices|ofl|third_party_notices)(\.(txt|md|markdown|rst))?$|^requirements.*\.txt$", re.I)
STOP = set("""a about above after again against all also am an and any are as at be because been
before being below between both but by can could did do does doing down during each few for from
further had has have having he her here hers him his how i if in into is it its itself just me more
most my no nor not now of off on once only or other our out over own same she should so some such
than that the their them then there these they this those through to too under until up use used
using very was we were what when where which while who whom why will with would you your yours
one two three first second new also may might must make made like get gets got via per etc e g
eg ie vs""".split())
GENERIC = set("""never always without every keep read name names text thing things way ways want need
needs good bad better best great real really still even much many lot lots something anything nothing
case cases example examples note notes see look looks show shows step steps work works working part
parts point points time times small large big right wrong full whole same different other others
another each both either first last next before after file files line lines page pages user users
section sections item items value values set sets run runs make makes give gives take takes""".split())
NEG = re.compile(r"\b(never|don't|do not|avoid|no longer|instead of|ban(?:ned)?|stop|refuse|not)\b", re.I)
POS = re.compile(r"\b(always|must|use|prefer|should|required?|default to|keep)\b", re.I)
HIDDEN = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff\u00ad]")
SECRETS = [
    ("email", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("phone", re.compile(r"(?<!\w)\+?\d[\d ()/-]{8,}\d(?!\w)")),
    ("key", re.compile(r"\b(sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|xox[bpas]-[\w-]{10,}|AIza[\w-]{30,})\b")),
    ("iban", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}\b")),
]


# ---------------------------------------------------------------- reading

def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def node_id(kind, domain, title):
    """ai-blueprint content address: same knowledge, same id, on any account."""
    raw = "%s|%s|%s" % (kind, norm(domain), norm(title))
    return "k_" + hashlib.sha1(raw.encode("utf-8")).hexdigest()[:12]


def load_blueprint(path):
    with open(path, encoding="utf-8", errors="ignore") as fh:
        txt = fh.read()
    if path.endswith(".md"):
        m = re.search(r"```json[ \t]+blueprint\s*\n(.*?)```", txt, re.S)
        if not m:
            return None
        txt = m.group(1)
    try:
        data = json.loads(txt)
    except ValueError:
        return None
    if isinstance(data, dict) and data.get("format") == "ai-blueprint":
        return data
    return None


def is_blueprint_path(p):
    return p.endswith(".blueprint.json") or p.endswith(".blueprint.md")


def iter_units(text):
    """Yield rule-sized pieces: bullets, table rows, short paragraphs, sentences."""
    in_code = False
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line or set(line) <= set("|-: "):
            continue
        if len(line) > 400:
            for part in re.split(r"(?<=[.!?])\s+", line):
                if len(part) > 20:
                    yield no, part
        elif len(line) > 15:
            yield no, line


def parse_source_args(items):
    """'label=path' or 'path' -> list of (label, path)."""
    out = []
    for it in items:
        if "=" in it and not os.path.exists(it):
            label, path = it.split("=", 1)
        else:
            path = it
            base = os.path.basename(os.path.normpath(path))
            label = re.sub(r"\.blueprint\.(json|md)$", "", base)
        out.append((label, path))
    return out


def read_sources(pairs):
    """Return {label: [unit dict]} where a unit has text, file, line, and optional domain/kind.
    read_sources.chars holds the characters read per source, the cost of reading it whole."""
    data = {}
    read_sources.chars = {}
    for label, path in pairs:
        units = []
        files = []
        chars = 0
        if os.path.isdir(path):
            for dp, dns, fns in os.walk(path):
                dns[:] = [d for d in dns if d not in SKIP_DIRS]
                for f in sorted(fns):
                    if not SKIP_FILES.match(f):
                        files.append(os.path.join(dp, f))
        elif os.path.isfile(path):
            files.append(path)
        else:
            print("warning: not found:", path, file=sys.stderr)
            continue
        for fp in files:
            rel = os.path.relpath(fp, path) if os.path.isdir(path) else os.path.basename(fp)
            if is_blueprint_path(fp) or (fp.endswith(".json") and os.path.getsize(fp) < MAX_BYTES):
                bp = load_blueprint(fp)
                if bp:
                    chars += os.path.getsize(fp)
                    for n in bp.get("nodes", []):
                        units.append({"text": (n.get("title", "") + ": " + n.get("body", "")).strip(),
                                      "file": rel, "domain": n.get("domain", ""), "kind": n.get("kind", ""),
                                      "node": n.get("id", "")})
                    continue
            if not fp.lower().endswith(TEXT_EXT) or os.path.getsize(fp) > MAX_BYTES:
                continue
            with open(fp, encoding="utf-8", errors="ignore") as fh:
                body = fh.read()
            chars += len(body)
            for no, u in iter_units(body):
                units.append({"text": u, "file": rel, "line": no})
        data[label] = units
        read_sources.chars[label] = chars
    return data


# ---------------------------------------------------------------- concepts

def load_concepts(path):
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    raw = raw.get("concepts", raw)
    load_concepts.raw = raw
    return compile_concepts(raw)


def compile_concepts(raw):
    compiled = {}
    for name, pats in raw.items():
        if isinstance(pats, str):
            pats = [pats]
        parts = []
        for p in pats:
            if p.startswith("re:"):
                parts.append("(?:%s)" % p[3:])
            else:
                parts.append(r"\b%s\b" % re.escape(p).replace(r"\ ", r"[\s_-]+"))
        compiled[name] = re.compile("|".join(parts), re.I)
    return compiled


def stem(w):
    for suf in ("ings", "ing", "ies", "ed", "es", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[:-len(suf)]
    return w


def tokens(text):
    return [w for w in re.findall(r"[a-z][a-z0-9+#.-]{2,}", text.lower()) if w not in STOP]


def cmd_discover(a):
    data = read_sources(parse_source_args(a.sources))
    if not data:
        sys.exit("no readable sources")
    per_source = defaultdict(Counter)
    for label, units in data.items():
        for u in units:
            t = u["text"]
            weight = 3 if t.startswith("#") else 1
            for b in re.findall(r"\*\*([^*]{3,40})\*\*", t):
                per_source[label][norm(b)] += 3
            if u.get("domain"):
                per_source[label][norm(u["domain"].replace("/", " "))] += 3
            toks = [w for w in tokens(t.lstrip("#").strip()) if w not in GENERIC]
            if weight > 1:
                for w in toks:
                    per_source[label][w] += weight
            for x, y in zip(toks, toks[1:]):
                per_source[label][x + " " + y] += weight
    nsrc = len(per_source)
    min_src = a.min_sources or (2 if nsrc > 1 else 1)
    scores = {}
    for term in set().union(*per_source.values()):
        present = [s for s in per_source if per_source[s][term] > 0]
        total = sum(per_source[s][term] for s in present)
        if len(present) < min_src or total < 3 or len(term) < 4:
            continue
        scores[term] = len(present) * math.log(1 + total) * (1.3 if " " in term else 1.0)
    top = sorted(scores, key=scores.get, reverse=True)
    picked = []
    for t in top:
        if any(t in p.split(" ") or p in t.split(" ") for p in picked if " " in t or " " in p):
            continue
        picked.append(t)
        if len(picked) >= a.top:
            break
    out = {"concepts": {t.replace(" ", "-"): [t] for t in picked}}
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("sources: %d  candidate concepts: %d  written to %s" % (nsrc, len(picked), a.out))
    print("Next: merge synonyms, rename to meaningful topics, add keywords, then run map.")
    for t in picked:
        cover = sum(1 for s in per_source if per_source[s][t] > 0)
        print("  %-32s in %d of %d sources" % (t, cover, nsrc))


# ---------------------------------------------------------------- map

def tag(data, concepts, domains_as_concepts):
    edges = defaultdict(lambda: {"count": 0, "samples": [], "units": []})
    for label, units in data.items():
        for i, u in enumerate(units):
            hit = [c for c, rx in concepts.items() if rx.search(u["text"])]
            if domains_as_concepts and u.get("domain"):
                hit.append("domain:" + u["domain"])
            for c in set(hit):
                e = edges[(label, c)]
                e["count"] += 1
                e["units"].append(i)
                if len(e["samples"]) < 3:
                    e["samples"].append(u["text"][:220])
    return edges


def find_tensions(data, edges, limit):
    by_concept = defaultdict(list)
    for (label, c), e in edges.items():
        for i in e["units"]:
            by_concept[c].append((label, data[label][i]["text"]))
    found = []
    seen = set()
    for c, items in by_concept.items():
        neg = [(l, t, set(tokens(t))) for l, t in items if NEG.search(t)]
        pos = [(l, t, set(tokens(t))) for l, t in items if POS.search(t) and not NEG.search(t)]
        for ln, tn, kn in neg[:400]:
            for lp, tp, kp in pos[:400]:
                if ln == lp:
                    continue
                shared = kn & kp
                if len(shared) < 2:
                    continue
                jac = len(shared) / float(len(kn | kp) or 1)
                if jac < 0.15:
                    continue
                key = (min(tn, tp), max(tn, tp))
                if key in seen:
                    continue
                seen.add(key)
                found.append((jac * len(shared), c, ln, tn, lp, tp, sorted(shared)[:6]))
    found.sort(reverse=True)
    return found[:limit]

# ---------------------------------------------------------------- tree

def build_tree(labels, edges, data, min_count, threshold):
    """Families of sources that speak of the same things, who works with whom, and the bridges.

    Each source becomes a vector over concepts: the share of its lines on a concept, weighted
    down for concepts nearly every source covers. Cosine similarity, then average linkage
    clustering until no two groups are more alike than the threshold.
    """
    n = len(labels)
    count = defaultdict(dict)
    for (l, c), e in edges.items():
        if e["count"] >= min_count:
            count[l][c] = e["count"]
    df = Counter(c for l in labels for c in count[l])
    vec = {}
    for l in labels:
        size = float(len(data[l]) or 1)
        vec[l] = {c: (k / size) * math.log((n + 1.0) / df[c]) for c, k in count[l].items()}

    def cos(a, b):
        va, vb = vec[a], vec[b]
        dot = sum(v * vb.get(c, 0.0) for c, v in va.items())
        na = math.sqrt(sum(v * v for v in va.values())) or 1.0
        nb = math.sqrt(sum(v * v for v in vb.values())) or 1.0
        return dot / (na * nb)

    sim = {(a, b): cos(a, b) for a in labels for b in labels if a != b}
    groups = [[l] for l in labels]
    while len(groups) > 1:
        best, pair = -1.0, None
        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                v = sum(sim[(a, b)] for a in groups[i] for b in groups[j]) / (len(groups[i]) * len(groups[j]))
                if v > best:
                    best, pair = v, (i, j)
        if best < threshold:
            break
        i, j = pair
        groups[i] = groups[i] + groups[j]
        del groups[j]

    def top_concepts(members, k):
        tot = Counter()
        for m in members:
            for c, v in vec[m].items():
                tot[c] += v / len(members)
        return [c for c, _ in tot.most_common(k)]

    families = []
    for g in groups:
        g.sort(key=lambda m: -len(data[m]))
        families.append({"members": g, "themes": top_concepts(g, 3)})
    families.sort(key=lambda f: (-len(f["members"]), f["members"][0]))
    for k, f in enumerate(families, 1):
        f["id"] = k
    fam_of = {m: f["id"] for f in families for m in f["members"]}

    works = {}
    for l in labels:
        others = sorted((o for o in labels if o != l), key=lambda o: -sim[(l, o)])[:3]
        row = []
        for o in others:
            if sim[(l, o)] <= 0:
                continue
            shared = sorted(set(count[l]) & set(count[o]), key=lambda c: -min(vec[l][c], vec[o][c]))[:3]
            row.append({"source": o, "through": shared, "similarity": round(sim[(l, o)], 3)})
        works[l] = row

    bridges = []
    for a in range(len(families)):
        for b in range(a + 1, len(families)):
            fa, fb = families[a]["members"], families[b]["members"]
            score = Counter()
            for c in df:
                ka = sum(1 for m in fa if c in count[m])
                kb = sum(1 for m in fb if c in count[m])
                if ka and kb:
                    # pairs across the two families that share the concept, weighted toward distinctive concepts
                    score[c] = (ka * kb) / float(len(fa) * len(fb)) * math.log((n + 1.0) / df[c]) * math.sqrt(ka * kb)
            if score:
                top = score.most_common(3)
                bridges.append({"families": [families[a]["id"], families[b]["id"]],
                                "through": [c for c, _ in top], "strength": round(top[0][1], 4)})
    bridges.sort(key=lambda x: -x["strength"])
    return {"families": families, "family_of": fam_of, "works_with": works, "bridges": bridges}


def write_tree(path, tree, data):
    fams = tree["families"]
    name = {f["id"]: ", ".join(c.replace("-", " ") for c in f["themes"][:2]) for f in fams}
    md = ["# Skill tree", "",
          "Sources grouped into families by the concepts they speak of most. A family is named here by its strongest concepts; rename it to what its members are for. Use it to choose which source to load for a task, which ones to load together, and where one hands off to another.", "",
          "Families: %d. Sources: %d." % (len(fams), sum(len(f["members"]) for f in fams)), "", "## Families", ""]
    for f in fams:
        md.append("### %d. %s" % (f["id"], name[f["id"]]))
        md.append("")
        md.append("Strongest concepts: %s." % ", ".join(c.replace("-", " ") for c in f["themes"]))
        md.append("")
        for m in f["members"]:
            md.append("- %s (%d lines)" % (m, len(data[m])))
        md.append("")
    md += ["## Works with", "",
           "For each source, the sources most alike in what they cover, and the concepts that tie them. Load these together, or hand off between them.", "",
           "| source | works with | through |", "|---|---|---|"]
    for f in fams:
        for m in f["members"]:
            row = tree["works_with"][m]
            md.append("| %s | %s | %s |" % (m, ", ".join(r["source"] for r in row) or ".",
                                             "; ".join(", ".join(c.replace("-", " ") for c in r["through"]) for r in row) or "."))
    md += ["", "## Bridges between families", "",
           "The concepts two families share most. This is where a task moves from one family to the other.", ""]
    for b in tree["bridges"][:15]:
        x, y = b["families"]
        md.append("- %d and %d (%s / %s): %s" % (x, y, name[x], name[y], ", ".join(c.replace("-", " ") for c in b["through"])))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")


def write_index(path, data, edges, concepts_raw, min_count):
    """Everything query needs, so a question never has to reread the sources."""
    tags = defaultdict(list)
    for (l, c), e in edges.items():
        for i in e["units"]:
            tags[(l, i)].append(c)
    units = []
    for l, us in data.items():
        for i, u in enumerate(us):
            cs = sorted(tags.get((l, i), []))
            units.append([l, u.get("file", ""), u.get("line", u.get("node", "")), u["text"], cs])
    idx = {"version": 1, "chars": dict(getattr(read_sources, "chars", {})), "concepts": concepts_raw or {},
           "units": units}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(idx, fh, separators=(",", ":"))


def cmd_map(a):
    pairs = parse_source_args(a.sources)
    data = read_sources(pairs)
    if not data:
        sys.exit("no readable sources")
    if a.concepts:
        concepts = load_concepts(a.concepts)
    else:
        concepts = {}
        if not any(u.get("domain") for us in data.values() for u in us):
            sys.exit("no --concepts given and no blueprint domains found; run discover first")
    has_bp = any(u.get("domain") for us in data.values() for u in us)
    edges = tag(data, concepts, a.domains or has_bp)
    if a.min_count is None:
        a.min_count = 1 if has_bp else 2
    os.makedirs(a.out, exist_ok=True)

    labels = list(data)
    concept_names = sorted({c for (_, c) in edges} | set(concepts))
    tree = build_tree(labels, edges, data, a.min_count, a.family_threshold)
    nodes = [{"id": l, "type": "source", "group": l.split("/")[0], "units": len(data[l]),
              "family": tree["family_of"][l]} for l in labels]
    nodes += [{"id": c, "type": "concept"} for c in concept_names]
    links = [{"source": l, "target": c, "count": e["count"], "samples": e["samples"]}
             for (l, c), e in edges.items() if e["count"] >= a.min_count]
    with open(os.path.join(a.out, "atlas.json"), "w", encoding="utf-8") as fh:
        json.dump({"sources": labels, "concepts": concept_names, "nodes": nodes, "links": links,
                   "families": [{"id": f["id"], "themes": f["themes"], "members": f["members"]} for f in tree["families"]],
                   "works_with": tree["works_with"], "bridges": tree["bridges"]}, fh, indent=1)
    write_tree(os.path.join(a.out, "tree.md"), tree, data)
    write_index(os.path.join(a.out, "index.json"), data, edges, getattr(load_concepts, "raw", {}) if a.concepts else {}, a.min_count)

    groups = sorted({l.split("/")[0] for l in labels})
    strength = defaultdict(lambda: defaultdict(int))
    for (l, c), e in edges.items():
        strength[c][l.split("/")[0]] += e["count"]
    rows = []
    for c in concept_names:
        row = [strength[c].get(g, 0) for g in groups]
        cover = sum(1 for v in row if v >= a.min_count)
        rows.append((cover, sum(row), c, row))
    rows.sort(reverse=True)
    shared = [r for r in rows if r[0] >= 2]
    single = [r for r in rows if r[0] == 1]
    empty = [r for r in rows if r[0] == 0]
    md = ["# Overlap", "",
          "Tagged lines per concept per source. A concept covered by two or more sources is an overlap zone: decide one owner and one wording for it. Counts show where a topic is discussed, not how well.", "",
          "Sources: %d. Concepts: %d. Shared: %d. Single source: %d. Empty: %d." % (len(groups), len(concept_names), len(shared), len(single), len(empty)), "",
          "| concept | " + " | ".join(groups) + " | sources |", "|" + "---|" * (len(groups) + 2)]
    for cover, total, c, row in rows:
        md.append("| %s | %s | %d |" % (c, " | ".join(str(v) if v else "." for v in row), cover))
    if single:
        md += ["", "## Unique contributions", "", "Concepts only one source covers. These are what each source adds that nothing else does.", ""]
        for cover, total, c, row in single:
            md.append("- %s: %s" % (c, groups[[i for i, v in enumerate(row) if v >= a.min_count][0]]))
    if empty:
        md += ["", "## Gaps", "", "Concepts in your list that no source covers: " + ", ".join(r[2] for r in empty)]
    with open(os.path.join(a.out, "overlap.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")

    ten = find_tensions(data, edges, a.tensions)
    tm = ["# Tension candidates", "",
          "Pairs of lines from different sources on the same concept where one prescribes and the other prohibits, with shared vocabulary. These are candidates found by pattern, not verdicts: read both, decide whether they truly disagree, and if so decide which rule holds.", ""]
    for n, (score, c, ln, tn, lp, tp, sh) in enumerate(ten, 1):
        tm += ["## %d. %s" % (n, c), "", "- **%s:** %s" % (ln, tn), "- **%s:** %s" % (lp, tp),
               "- shared terms: %s" % ", ".join(sh), ""]
    if not ten:
        tm.append("None found.")
    with open(os.path.join(a.out, "tensions.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(tm) + "\n")

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "atlas_template.html"), encoding="utf-8") as fh:
        html = fh.read()
    blob = json.dumps({"nodes": nodes, "links": links,
                       "families": [{"id": f["id"], "themes": f["themes"], "size": len(f["members"])} for f in tree["families"]]}).replace("</", "<\\/").replace("<!--", "<\\!--")
    with open(os.path.join(a.out, "atlas.html"), "w", encoding="utf-8") as fh:
        fh.write(html.replace("/*ATLAS_DATA*/null", blob))
    print("sources: %d  units: %d  concepts: %d  links: %d  shared: %d  unique: %d  gaps: %d  tensions: %d  families: %d"
          % (len(labels), sum(len(v) for v in data.values()), len(concept_names), len(links),
             len(shared), len(single), len(empty), len(ten), len(tree["families"])))
    print("wrote", ", ".join(os.path.join(a.out, f) for f in ("atlas.json", "overlap.md", "tensions.md", "tree.md", "index.json", "atlas.html")))


# ---------------------------------------------------------------- query

def est_tokens(chars):
    """Rough token count: about four characters per token for English text."""
    return int(round(chars / 4.0))


def cmd_query(a):
    path = os.path.join(a.atlas, "index.json") if os.path.isdir(a.atlas) else a.atlas
    if not os.path.exists(path):
        sys.exit("no index.json in %s; run map first" % a.atlas)
    with open(path, encoding="utf-8") as fh:
        idx = json.load(fh)
    text = " ".join(a.question)
    rx = compile_concepts(idx.get("concepts", {})) if idx.get("concepts") else {}
    hit_concepts = {c for c, r in rx.items() if r.search(text)}
    words = {stem(w) for w in tokens(text)}
    want = set(a.source or [])
    # a one word question can only score one point a line; never ask for more than the question can give
    floor = max(1, min(a.min_score, len(words)))
    scored = []
    for src, f, line, t, cs in idx["units"]:
        if want and src not in want:
            continue
        uw = {stem(w) for w in tokens(t)}
        overlap = len(words & uw)
        cc = len(hit_concepts.intersection(cs))
        if not overlap and not cc:
            continue
        score = 3 * cc + overlap
        if score < floor:
            continue
        scored.append((score, src, f, line, t))
    scored.sort(key=lambda x: -x[0])
    # rank sources by their best five lines, so a large source does not win on volume alone
    per = defaultdict(list)
    for item in scored:
        per[item[1]].append(item)
    by_src = Counter({src: sum(x[0] for x in items[:5]) for src, items in per.items()})
    ranked = [src for src, _ in by_src.most_common()]
    # best lines first; on a tie, the line from the better ranked source
    pos = {src: i for i, src in enumerate(ranked)}
    queue = sorted(scored, key=lambda x: (-x[0], pos[x[1]]))
    used, out = 0, []
    for sc, src, f, line, t in queue:
        cost = est_tokens(len(t) + len(src) + len(f) + 12)
        if used + cost > a.budget:
            break
        used += cost
        out.append((src, f, line, t))
    total = sum(idx.get("chars", {}).values())
    print("question: %s" % text)
    print("concepts: %s" % (", ".join(sorted(hit_concepts)) or "none matched; using words only"))
    print("sources that speak most of this: %s" % (", ".join("%s (%d)" % (s, v) for s, v in by_src.most_common(5)) or "none"))
    print()
    for src, f, line, t in out:
        print("%s/%s:%s  %s" % (src, f, line, t))
    print()
    if out:
        top = by_src.most_common(1)[0][0]
        print("returned about %d tokens in %d line%s. Reading every mapped source whole would be about %d tokens; reading only %s whole, about %d."
              % (used, len(out), "" if len(out) == 1 else "s", est_tokens(total), top, est_tokens(idx.get("chars", {}).get(top, 0))))
    else:
        print("nothing matched. Try other words, or add a concept for this topic and map again.")


# ---------------------------------------------------------------- blueprint tools

KINDS = {"procedure", "casebook", "environment", "decision", "directive", "fact", "tool",
         "connector", "skill", "repo", "glossary", "open_thread"}
RELS = {"uses", "part_of", "fixes", "depends_on", "refines", "contradicts", "replaces", "related"}


def need_bp(path):
    bp = load_blueprint(path)
    if not bp:
        sys.exit("%s is not an ai-blueprint file" % path)
    return bp


def check_blueprint(bp):
    problems = []
    ids = set()
    for n in bp.get("nodes", []):
        for f in ("id", "kind", "domain", "title", "body"):
            if not n.get(f):
                problems.append("node %s missing %s" % (n.get("id", "?"), f))
        if n.get("kind") and n["kind"] not in KINDS:
            problems.append("node %s unknown kind %s" % (n.get("id"), n["kind"]))
        want = node_id(n.get("kind", ""), n.get("domain", ""), n.get("title", ""))
        if n.get("id") != want:
            problems.append("node %r id should be %s" % (n.get("title", "")[:40], want))
        if n.get("id") in ids:
            problems.append("duplicate id %s" % n.get("id"))
        ids.add(n.get("id"))
    for e in bp.get("edges", []):
        if e.get("from") not in ids or e.get("to") not in ids:
            problems.append("edge %s -> %s points at a missing node" % (e.get("from"), e.get("to")))
        if e.get("rel") not in RELS:
            problems.append("edge %s -> %s unknown rel %s" % (e.get("from"), e.get("to"), e.get("rel")))
    return problems


def cmd_validate(a):
    bp = need_bp(a.file)
    if a.fix:
        remap = {}
        for n in bp.get("nodes", []):
            new = node_id(n.get("kind", ""), n.get("domain", ""), n.get("title", ""))
            remap[n.get("id")] = new
            n["id"] = new
        for e in bp.get("edges", []):
            e["from"], e["to"] = remap.get(e["from"], e["from"]), remap.get(e["to"], e["to"])
        for x in bp.get("ledger", []) + bp.get("attachments", []):
            if x.get("node") in remap:
                x["node"] = remap[x["node"]]
        with open(a.fix, "w", encoding="utf-8") as fh:
            json.dump(bp, fh, indent=1, ensure_ascii=False)
        print("ids recomputed, fixed copy written to", a.fix)
    problems = check_blueprint(bp)
    print("nodes: %d  edges: %d  problems: %d" % (len(bp.get("nodes", [])), len(bp.get("edges", [])), len(problems)))
    for p in problems[:200]:
        print("  " + p)
    sys.exit(1 if problems else 0)


def cmd_scan(a):
    hits = []
    for path in a.files:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            for i, line in enumerate(fh, 1):
                if HIDDEN.search(line):
                    hits.append((path, i, "hidden character", ""))
                for name, rx in SECRETS:
                    for m in rx.finditer(line):
                        if name == "phone" and len(re.sub(r"\D", "", m.group(0))) < 9:
                            continue
                        hits.append((path, i, name, m.group(0)[:6] + "..."))
    for h in hits:
        print("%s:%d  %s  %s" % h)
    print("findings: %d" % len(hits))
    sys.exit(1 if hits else 0)


def cmd_merge(a):
    base = need_bp(a.base)
    inc = need_bp(a.incoming)
    label = (inc.get("source") or {}).get("account_label") or os.path.basename(a.incoming)
    have = {n["id"]: n for n in base.get("nodes", [])}
    titles = defaultdict(list)
    for n in base.get("nodes", []):
        titles[norm(n.get("domain", "").split("/")[0])].append(n)
    plan = {"add": [], "same": [], "different": [], "similar": []}
    for n in inc.get("nodes", []):
        nid = n.get("id") or node_id(n["kind"], n["domain"], n["title"])
        n["id"] = nid
        if nid in have:
            same = norm(have[nid].get("body", "")) == norm(n.get("body", ""))
            plan["same" if same else "different"].append(n)
            continue
        tk = {stem(w) for w in tokens(n.get("title", ""))}
        near = None
        for b in titles[norm(n.get("domain", "").split("/")[0])]:
            bk = {stem(w) for w in tokens(b.get("title", ""))}
            if tk and bk and len(tk & bk) / float(len(tk | bk)) >= 0.6:
                near = b
                break
        plan["add"].append(n)
        if near:
            plan["similar"].append((n, near))
    lines = ["# Merge plan: %s into %s" % (label, os.path.basename(a.base)), "",
             "add %d, skip as identical %d, conflicting %d, possible duplicates among adds %d" %
             (len(plan["add"]), len(plan["same"]), len(plan["different"]), len(plan["similar"])), ""]
    if plan["different"]:
        lines += ["## Conflicts: same knowledge, different content", "",
                  "The current version stays; the incoming one is kept beside it, labelled with its source.", ""]
        for n in plan["different"]:
            lines += ["- **%s** (%s, %s)" % (n["title"], n["kind"], n["domain"]),
                      "  - current: %s" % have[n["id"]].get("body", "")[:300],
                      "  - %s: %s" % (label, n.get("body", "")[:300])]
    if plan["similar"]:
        lines += ["", "## Possible duplicates", "", "Different ids but very similar titles in the same domain. Review before keeping both.", ""]
        for n, b in plan["similar"]:
            lines.append("- incoming \"%s\" vs current \"%s\"" % (n["title"], b["title"]))
    if plan["add"]:
        lines += ["", "## New", ""] + ["- %s: %s (%s)" % (n["kind"], n["title"], n["domain"]) for n in plan["add"]]
    text = "\n".join(lines) + "\n"
    if a.plan:
        with open(a.plan, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("plan written to", a.plan)
    else:
        print(text)
    if a.write:
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        merged = json.loads(json.dumps(base))
        seq = max([x.get("seq", 0) for x in merged.get("ledger", [])] or [0])
        for n in plan["add"]:
            n.setdefault("provenance", []).append({"type": "import", "ref": label, "date": now[:7]})
            merged.setdefault("nodes", []).append(n)
            seq += 1
            merged.setdefault("ledger", []).append({"seq": seq, "at": now, "op": "add", "node": n["id"],
                                                    "note": "imported from %s" % label})
        for n in plan["different"]:
            merged.setdefault("conflicts", []).append({"node": n["id"], "source": label,
                                                       "incoming": n})
            seq += 1
            merged.setdefault("ledger", []).append({"seq": seq, "at": now, "op": "merge", "node": n["id"],
                                                    "note": "conflicting version from %s kept in conflicts" % label})
        known = {n["id"] for n in merged["nodes"]}
        for e in inc.get("edges", []):
            if e.get("from") in known and e.get("to") in known and e not in merged.setdefault("edges", []):
                merged["edges"].append(e)
        att = {(x.get("node"), x.get("name")) for x in merged.get("attachments", [])}
        for x in inc.get("attachments", []):
            if x.get("node") in known and (x.get("node"), x.get("name")) not in att:
                merged.setdefault("attachments", []).append(x)
        with open(a.write, "w", encoding="utf-8") as fh:
            json.dump(merged, fh, indent=1, ensure_ascii=False)
        print("merged blueprint written to", a.write)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("discover", help="propose candidate concepts")
    d.add_argument("sources", nargs="+", help="path or label=path")
    d.add_argument("--out", default="concepts.json")
    d.add_argument("--top", type=int, default=40)
    d.add_argument("--min-sources", type=int, default=0)
    d.set_defaults(func=cmd_discover)

    m = sub.add_parser("map", help="build the atlas")
    m.add_argument("sources", nargs="+", help="path or label=path")
    m.add_argument("--concepts", help="concepts JSON; optional for blueprint sources")
    m.add_argument("--out", default="atlas")
    m.add_argument("--min-count", type=int, default=None, help="lines needed to count as covering a concept (default 2, or 1 for blueprints)")
    m.add_argument("--tensions", type=int, default=60, help="max tension candidates to list")
    m.add_argument("--domains", action="store_true", help="also use blueprint domains as concepts")
    m.add_argument("--family-threshold", type=float, default=0.2, help="how alike sources must be to share a family (0 to 1, default 0.2)")
    m.set_defaults(func=cmd_map)

    q = sub.add_parser("query", help="pull only the lines a question needs from a mapped atlas")
    q.add_argument("atlas", help="the folder map wrote, or its index.json")
    q.add_argument("question", nargs="+")
    q.add_argument("--budget", type=int, default=1500, help="most tokens to return, estimated at four characters each (default 1500)")
    q.add_argument("--source", action="append", help="limit to this source label; repeat for more")
    q.add_argument("--min-score", type=int, default=2, help="drop lines scoring below this (default 2, lowered for one word questions)")
    q.set_defaults(func=cmd_query)

    v = sub.add_parser("validate", help="check an ai-blueprint file")
    v.add_argument("file")
    v.add_argument("--fix", metavar="OUT", help="recompute ids and write a fixed copy")
    v.set_defaults(func=cmd_validate)

    s = sub.add_parser("scan", help="privacy and hidden character scan")
    s.add_argument("files", nargs="+")
    s.set_defaults(func=cmd_scan)

    g = sub.add_parser("merge", help="plan an additive blueprint merge")
    g.add_argument("base")
    g.add_argument("incoming")
    g.add_argument("--plan", help="write the plan to this markdown file")
    g.add_argument("--write", help="write the merged blueprint JSON here")
    g.set_defaults(func=cmd_merge)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
