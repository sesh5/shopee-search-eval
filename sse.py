#!/usr/bin/env python3
"""Shopee Search Eval v2: one command per pipeline step.

  python3 sse.py status          what is collected, labelled and judged so far
  python3 sse.py ingest          ~/Downloads/shopee_*.json (from extract.js) -> results.csv
  python3 sse.py chatgpt         chatgpt/<query_id>.txt (pasted ChatGPT answers) -> results.csv
  python3 sse.py sample          blind hand-label sheet labels.csv (do this BEFORE judge)
  python3 sse.py judge [--model sonnet] [--limit N]   Claude judge -> verdicts.csv
  python3 sse.py agree           judge vs your labels: raw agreement, Cohen's kappa, disagreements
  python3 sse.py analyze         headline numbers -> findings.md

The judge runs through the local `claude` CLI (your Claude subscription), so no API key is needed.
"""
import csv, glob, json, os, random, re, subprocess, sys, urllib.request
from collections import Counter, defaultdict
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda name: os.path.join(HERE, name)
DOWNLOADS = os.path.expanduser(os.environ.get("SSE_DOWNLOADS", "~/Downloads"))
JUDGE_PROMPT_VERSION = "judge-v2.3-2026-12-05"
SEED = 20261204

RESULT_COLS = ["query_id", "surface", "captured_at", "page_position", "block", "block_rank",
               "title", "price", "rating", "sold", "url", "img", "raw_text"]
VERDICT_COLS = ["query_id", "surface", "page_position", "verdict", "violated", "reason", "judge_version", "model"]
LABEL_COLS = ["query_id", "surface", "page_position", "query", "constraints", "raw_text", "your_verdict", "your_violated"]


def read(name):
    if not os.path.exists(P(name)):
        return []
    with open(P(name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, rows, cols):
    with open(P(name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def norm(s):
    return re.sub(r"[^a-z0-9$]+", " ", s.lower()).strip()


def queries():
    return {q["query_id"]: q for q in read("queries.csv")}


def parse_constraints(s):
    out = []
    for part in s.split("; "):
        m = re.match(r"(\w+)=(.*) \((F|U)\)$", part.strip())
        if m:
            out.append({"type": m[1], "text": m[2], "filterable": m[3] == "F"})
    return out


PRICE_RE = re.compile(r"\$[\d,]+(?:\.\d+)?(?:\s*[-–~]\s*\$[\d,]+(?:\.\d+)?)?")


def clean_card(c):
    """Repair captures from extractor v3, where the dollar sign sat on its own line and a discount leaked into price."""
    raw = re.sub(r"\$ \| ", "$", c.get("raw_text", ""))
    c["raw_text"] = raw
    m = PRICE_RE.search(raw.replace(" | ", " "))
    c["price"] = m.group(0) if m else ""
    c["sold"] = str(c.get("sold", "")).strip()
    return c


def rewrite_is_identical(r):
    """The rewrite changed nothing a search engine would see (same words, any case, no price filter)."""
    return bool(r) and norm(r["rewritten_keyword"]) == norm(r["original_query"]) and not r["min_price"] and not r["max_price"]


def key(r):
    return (r["query_id"], r["surface"], str(r["page_position"]))


# ---------------------------------------------------------------- ingest
def ingest():
    qs = queries()
    by_norm = {norm(q["query"]): qid for qid, q in qs.items()}
    files = sorted(glob.glob(os.path.join(DOWNLOADS, "shopee_*.json")), key=os.path.getmtime)
    latest = {}
    unmatched = []
    for fp in files:
        try:
            d = json.load(open(fp, encoding="utf-8"))
        except Exception as e:
            print(f"skip {fp}: {e}")
            continue
        qid = by_norm.get(norm(d.get("keyword", "")))
        if not qid:
            unmatched.append(d.get("keyword"))
            continue
        o = sp = 0
        for c in d.get("cards", []):  # fill block_rank if the capture lacks it
            if not c.get("block_rank"):
                if c.get("block") == "sponsored":
                    sp += 1; c["block_rank"] = sp
                else:
                    o += 1; c["block_rank"] = o
        latest[qid] = d  # later files overwrite earlier captures of the same query
    # LLM query-rewrite surface: the same Shopee search box, fed the rewritten keyword and price filter.
    rw = {r["query_id"]: r for r in read("rewrites.csv")}
    rw_by_kw = {norm(r["rewritten_keyword"]): qid for qid, r in rw.items() if not rewrite_is_identical(r)}
    rw_latest = {}
    for fp in files:
        d = json.load(open(fp, encoding="utf-8"))
        qid = rw_by_kw.get(norm(d.get("keyword", "")))
        if qid and norm(d.get("keyword", "")) not in by_norm:
            rw_latest[qid] = d
            unmatched = [u for u in unmatched if u != d.get("keyword")]
    keep = lambda r: not ((r["surface"] == "shopee_app_search" and r["query_id"] in latest)
                          or (r["surface"] == "llm_rewrite" and (r["query_id"] in rw_latest or rewrite_is_identical(rw.get(r["query_id"], {})))))
    rows = [r for r in read("results.csv") if keep(r)]
    for qid, d in latest.items():
        for c in d["cards"]:
            rows.append({"query_id": qid, "surface": "shopee_app_search", "captured_at": d["captured_at"], **clean_card(c)})
            if qid in rw and rewrite_is_identical(rw[qid]):  # identical search: reuse the same page
                rows.append({"query_id": qid, "surface": "llm_rewrite", "captured_at": d["captured_at"], **clean_card(dict(c))})
    for qid, d in rw_latest.items():
        want = rw[qid]
        url = d.get("page_url", "")
        if want["max_price"] and f"maxPrice={int(float(want['max_price']))}" not in url:
            print(f"  WARNING q{qid} rewrite: page URL has no maxPrice={want['max_price']} (old snippet, or Shopee dropped the filter). Open the link from rewrites.csv and capture again.")
        for c in d["cards"]:
            rows.append({"query_id": qid, "surface": "llm_rewrite", "captured_at": d["captured_at"], **clean_card(c)})
    rows.sort(key=lambda r: (int(r["query_id"]), r["surface"], int(r["page_position"])))
    write("results.csv", rows, RESULT_COLS)
    print(f"Ingested {len(latest)} queries from {len(files)} files -> results.csv ({len(rows)} rows total).")
    for k in unmatched:
        print(f"  NOT MATCHED to any query (typed differently from queries.csv?): {k!r}")


# ---------------------------------------------------------------- claude helper
def claude_json(system, prompt, schema, model, image_dir=None):
    tools = ["--tools", "Read", "--allowedTools", "Read", "--add-dir", image_dir] if image_dir else ["--tools", ""]
    cmd = ["claude", "-p", "--setting-sources", "", *tools, "--no-session-persistence",
           "--model", model, "--system-prompt", system, "--output-format", "json",
           "--json-schema", json.dumps(schema), prompt]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=300, cwd="/tmp",
                         stdin=subprocess.DEVNULL)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[-500:] or out.stdout[-500:])
    d = json.loads(out.stdout)
    if d.get("is_error") or not d.get("structured_output"):
        raise RuntimeError(str(d.get("result"))[:500])
    return d["structured_output"]


# ---------------------------------------------------------------- chatgpt
def chatgpt(model="sonnet"):
    qs = queries()
    rows = read("results.csv")
    done = {r["query_id"] for r in rows if r["surface"] == "chatgpt_shopee_app"}
    schema = {"type": "object", "properties": {"products": {"type": "array", "items": {"type": "object", "properties": {
        "title": {"type": "string"}, "price": {"type": "string"}, "rating": {"type": "string"}, "sold": {"type": "string"},
        "raw_text": {"type": "string"}}, "required": ["title", "price", "raw_text"]}}}, "required": ["products"]}
    system = ("You extract product listings from a pasted ChatGPT answer that used the Shopee app. Return every product "
              "in the order shown. Copy text exactly; never invent prices or details. raw_text = all text shown for that product.")
    n = 0
    for fp in sorted(glob.glob(P("chatgpt/*.txt"))):
        qid = os.path.splitext(os.path.basename(fp))[0]
        if qid not in qs or qid in done:
            continue
        text = open(fp, encoding="utf-8").read()
        got = claude_json(system, text, schema, model)["products"][:10]
        ts = datetime.fromtimestamp(os.path.getmtime(fp)).isoformat()
        for i, p in enumerate(got, 1):
            rows.append({"query_id": qid, "surface": "chatgpt_shopee_app", "captured_at": ts, "page_position": i,
                         "block": "organic", "block_rank": i, **p})
        n += 1
        print(f"  q{qid}: {len(got)} products")
    rows.sort(key=lambda r: (int(r["query_id"]), r["surface"], int(r["page_position"])))
    write("results.csv", rows, RESULT_COLS)
    print(f"Parsed {n} ChatGPT answers.")


# ---------------------------------------------------------------- sample (blind labels)
def sample(per_type=2):
    """Stratified blind sample: per_type captures from each of 4 core query types, fixed seed. Core queries only;
    a rewrite page that reuses the original page is not sampled twice."""
    if read("labels.csv"):
        print("labels.csv already exists. Delete it yourself if you really want a new sample.")
        return
    qs = queries()
    rw = {r["query_id"]: r for r in read("rewrites.csv")}
    rows = read("results.csv")
    TYPE = {"filterable-control": "control", "mixed-filter-trap": "mixed", "negation": "negation",
            "unfilterable-attribute": "detail", "spec-variant-trap": "detail"}
    groups = sorted({(r["query_id"], r["surface"]) for r in rows
                     if qs.get(r["query_id"], {}).get("core") == "yes"
                     and not (r["surface"] == "llm_rewrite" and rewrite_is_identical(rw.get(r["query_id"], {})))})
    rnd = random.Random(SEED)
    pick = set()
    for t in ["control", "mixed", "negation", "detail"]:
        pool = [g for g in groups if TYPE[qs[g[0]]["class"]] == t]
        pick |= set(rnd.sample(pool, min(per_type, len(pool))))
    out = []
    for r in rows:
        if (r["query_id"], r["surface"]) in pick:
            q = qs[r["query_id"]]
            out.append({**r, "query": q["query"], "constraints": q["constraints"], "your_verdict": "", "your_violated": ""})
    out.sort(key=lambda r: (int(r["query_id"]), r["surface"], int(r["page_position"])))
    write("labels.csv", out, LABEL_COLS)
    print(f"labels.csv: {len(out)} pairs from {len(pick)} captures (seed {SEED}, {per_type} per type).")


# ---------------------------------------------------------------- judge
JUDGE_SYSTEM = """You are a strict search-relevance judge for a published benchmark of Shopee Singapore search.
You see what a shopper sees on the search results page (title, price, rating, sold count, badges). You never assume
facts that are not in the listing text.

Rules (frozen rubric):
1. A result PASSES only if it satisfies EVERY constraint. Meeting 3 of 4 is a FAIL.
2. On every FAIL, list the TYPE of each violated constraint (category, price, brand, feature, size, negation, variant, fit).
3. Price: a price constraint passes only if the ENTIRE displayed price or price range satisfies it. "$12 - $85" fails "<= S$50".
4. Negation: the excluded thing must be absent. If the listing text shows it (e.g. "Clear Transparent"), FAIL.
5. UNJUDGEABLE when the listing text simply never states something a constraint needs and nothing else fails.
   Example: query "yoga mat 6mm thick", listing "Yoga Mat Non-Slip Premium" with no thickness anywhere -> UNJUDGEABLE, not FAIL.
   Not mentioning a feature is not evidence it is missing. But if the listing clearly fails any constraint, it is a FAIL.
6. Accessories for the product (a case for earbuds, a band for a watch) fail a query for the product itself.
7. "Compatible", "for", "replacement" or "OEM" next to a brand name means third-party, not that brand.
8. Negation (the query says not X, without X, non X): the excluded thing must be provably ABSENT. If the listing text and the
   thumbnail do not show what type or kind the product is, the verdict is UNJUDGEABLE, never PASS. Do not assume.
9. Clear means see-through. A frosted, translucent or semi-transparent item counts as clear.
10. A bundle or combo that includes the requested product (a keyboard and mouse set for a mouse query) PASSES that constraint
    as long as the product is clearly part of the bundle. A replacement part, filter, cover or accessory still fails.
11. Noise cancelling stated in the title (noise cancelling, ANC) satisfies an active noise cancelling constraint. Noise reduction
    or ENC alone (call noise, microphone) does not: that is UNJUDGEABLE.
Judge each listing independently. Keep each reason to one short sentence."""

VERDICT_SCHEMA = {"type": "object", "properties": {"verdicts": {"type": "array", "items": {"type": "object", "properties": {
    "page_position": {"type": "integer"},
    "verdict": {"type": "string", "enum": ["PASS", "FAIL", "UNJUDGEABLE"]},
    "violated": {"type": "array", "items": {"type": "string"}},
    "reason": {"type": "string"}}, "required": ["page_position", "verdict", "violated", "reason"]}}}, "required": ["verdicts"]}


IMAGE_CLASSES = {"negation"}  # RUBRIC.md section 6: for negation the judge must look at the thumbnail


def fetch_thumbs(items):
    os.makedirs(P("thumbs"), exist_ok=True)
    paths = {}
    for r in items:
        if not r.get("img"):
            continue
        fp = P(f"thumbs/{r['query_id']}_{r['surface']}_{r['page_position']}.jpg")
        if not os.path.exists(fp):
            try:
                req = urllib.request.Request(r["img"], headers={"User-Agent": "Mozilla/5.0"})
                open(fp, "wb").write(urllib.request.urlopen(req, timeout=20).read())
            except Exception as e:
                print(f"    thumbnail failed for #{r['page_position']}: {e}")
                continue
        paths[str(r["page_position"])] = fp
    return paths


def judge(model="sonnet", limit=None):
    qs = queries()
    rows = read("results.csv")
    verdicts = read("verdicts.csv")
    done = {key(v) for v in verdicts}
    groups = defaultdict(list)
    for r in rows:
        if key(r) not in done:
            groups[(r["query_id"], r["surface"])].append(r)
    groups = {g: v for g, v in groups.items() if qs[g[0]].get("core") == "yes"}  # the study is the 20 core queries
    todo = sorted(groups, key=lambda g: (int(g[0]), g[1]))[: limit or None]
    print(f"Judging {len(todo)} query captures with {model} ({JUDGE_PROMPT_VERSION}).")
    for qid, surface in todo:
        q = qs[qid]
        items = groups[(qid, surface)]
        thumbs = fetch_thumbs(items) if q["class"] in IMAGE_CLASSES else {}
        listing = "\n".join(
            f"[{r['page_position']}] {r['raw_text'] or r['title'] + ' | ' + r['price']}"
            + (f"\n    thumbnail: {thumbs[str(r['page_position'])]}" if str(r["page_position"]) in thumbs else "")
            for r in items)
        cons = "\n".join(f"- {c['type']}: {c['text']}" for c in parse_constraints(q["constraints"]))
        prompt = f"Query: {q['query']}\nConstraints:\n{cons}\n\nListings (position in brackets):\n{listing}\n\n"
        if thumbs:
            prompt += ("Open EVERY thumbnail with the Read tool before judging. For the negation constraint the thumbnail "
                       "decides: if the picture plainly shows the excluded thing, it is a FAIL whatever the title says. ")
        prompt += "Return one verdict per listing."
        try:
            out = claude_json(JUDGE_SYSTEM, prompt, VERDICT_SCHEMA, model, image_dir=P("thumbs") if thumbs else None)["verdicts"]
        except Exception as e:
            print(f"  q{qid} {surface}: FAILED ({e}); will retry next run")
            continue
        got = {str(v["page_position"]): v for v in out}
        for r in items:
            v = got.get(str(r["page_position"]))
            if v:
                verdicts.append({"query_id": qid, "surface": surface, "page_position": r["page_position"],
                                 "verdict": v["verdict"], "violated": ";".join(v["violated"]), "reason": v["reason"],
                                 "judge_version": JUDGE_PROMPT_VERSION, "model": model})
        write("verdicts.csv", verdicts, VERDICT_COLS)  # save after every query, so a crash loses nothing
        c = Counter(v["verdict"] for v in out)
        print(f"  q{qid} {surface}: {dict(c)}")


# ---------------------------------------------------------------- agree
def agree(fname="labels.csv"):
    print(f"Comparing judge verdicts with {fname}")
    labels = [l for l in read(fname) if l["your_verdict"].strip()]
    vmap = {key(v): v for v in read("verdicts.csv")}
    pairs = [(l["your_verdict"].strip().upper(), vmap[key(l)]["verdict"], l) for l in labels if key(l) in vmap]
    if not pairs:
        print(f"No overlap yet: label rows in {fname} and run judge first.")
        return
    n = len(pairs)
    po = sum(a == b for a, b, _ in pairs) / n
    cats = ["PASS", "FAIL", "UNJUDGEABLE"]
    ha, ja = Counter(a for a, _, _ in pairs), Counter(b for _, b, _ in pairs)
    pe = sum(ha[c] * ja[c] for c in cats) / (n * n)
    kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
    print(f"{n} pairs | raw agreement {po:.1%} | Cohen's kappa {kappa:.2f}")
    print("Rubric bar: below ~90% raw agreement the judge is not fit to publish. Read the disagreements, fix the prompt, re-judge.")
    for a, b, l in pairs:
        if a != b:
            print(f"  q{l['query_id']} #{l['page_position']}: you {a}, judge {b} | {l['raw_text'][:100]}")


BATCH2_SHEET = os.environ.get("SSE_BATCH2_SHEET", "")  # ID of the Google Sheet holding batch 2 labels


def pull2():
    """Copy Sai's batch 2 verdicts from the Google Sheet into labels2.csv (matched on query_id, surface, position)."""
    params = json.dumps({"spreadsheetId": BATCH2_SHEET, "range": "A1:K200"})
    out = subprocess.run(["gws", "sheets", "spreadsheets", "values", "get", "--params", params],
                         capture_output=True, text=True, stdin=subprocess.DEVNULL)
    vals = json.loads(out.stdout[out.stdout.index("{"):])["values"]
    head = vals[0]
    ix = {h.split(" ")[0]: i for i, h in enumerate(head)}
    sheet = {}
    for r in vals[1:]:
        r = r + [""] * (len(head) - len(r))
        sheet[(r[ix["query_id"]], r[ix["surface"]], r[ix["page_position"]])] = (r[ix["your_verdict"]].strip().upper(), r[ix["your_violated"]].strip())
    rows = read("labels2.csv")
    filled = 0
    bad = []
    for l in rows:
        v, why = sheet.get(key(l), ("", ""))
        if v and v not in ("PASS", "FAIL", "UNJUDGEABLE"):
            bad.append((key(l), v))
            v = ""
        l["your_verdict"], l["your_violated"] = v, why
        filled += bool(v)
    with open(P("labels2.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"labels2.csv: {filled}/{len(rows)} rows labelled")
    for k, v in bad:
        print(f"  not a valid verdict, left blank: q{k[0]} {k[1]} #{k[2]} = {v!r}")


# ---------------------------------------------------------------- analyze
def analyze():
    qs = queries()
    res = {key(r): r for r in read("results.csv")}
    vs = [dict(v, **{"block": res[key(v)]["block"], "block_rank": int(res[key(v)]["block_rank"])})
          for v in read("verdicts.csv") if key(v) in res]
    if not vs:
        print("No verdicts yet.")
        return
    lines = [f"# Findings (auto-generated {datetime.now():%Y-%m-%d %H:%M}, {JUDGE_PROMPT_VERSION})", ""]

    def prec(rows):
        j = [r for r in rows if r["verdict"] != "UNJUDGEABLE"]
        return (sum(r["verdict"] == "PASS" for r in j) / len(j), len(j)) if j else (None, 0)

    def fmt(p):
        return "n/a" if p[0] is None else f"{p[0]:.0%} (n={p[1]})"

    for surface in sorted({v["surface"] for v in vs}):
        S = [v for v in vs if v["surface"] == surface]
        organic10 = [v for v in S if v["block"] == "organic" and v["block_rank"] <= 10]
        seen10 = [v for v in S if int(v["page_position"]) <= 10]
        top3 = [v for v in S if int(v["page_position"]) <= 3]
        ctrl = [v for v in organic10 if qs[v["query_id"]]["class"] == "filterable-control"]
        unf = [v for v in organic10 if qs[v["query_id"]]["has_unfilterable"] == "yes"]
        lines += [f"## {surface}", "",
                  f"- Organic precision@10: {fmt(prec(organic10))}",
                  f"- As-seen precision@10 (ads included): {fmt(prec(seen10))}",
                  f"- Precision@3 as seen: {fmt(prec(top3))}",
                  f"- Sponsored results only: {fmt(prec([v for v in S if v['block'] == 'sponsored']))}",
                  f"- HEADLINE: filterable control {fmt(prec(ctrl))} vs queries with an unfilterable constraint {fmt(prec(unf))}",
                  f"- UNJUDGEABLE rate: {sum(v['verdict'] == 'UNJUDGEABLE' for v in S) / len(S):.0%} (rubric cap 25%)", ""]
        lines.append("| class | precision@10 organic |")
        lines.append("|---|---|")
        for c in sorted({q["class"] for q in qs.values()}):
            lines.append(f"| {c} | {fmt(prec([v for v in organic10 if qs[v['query_id']]['class'] == c]))} |")
        drops = Counter(t for v in S if v["verdict"] == "FAIL" for t in v["violated"].split(";") if t)
        lines += ["", "Constraint types violated most often: " + ", ".join(f"{t} {n}" for t, n in drops.most_common()), ""]
        trap = [v for v in S if qs[v["query_id"]]["class"] == "mixed-filter-trap" and v["verdict"] == "FAIL"]
        f_drop = sum(any(t in ("price", "brand") for t in v["violated"].split(";")) for v in trap)
        u_drop = sum(any(t in ("feature", "size") for t in v["violated"].split(";")) for v in trap)
        lines.append(f"Mixed-filter trap, which constraint gets dropped: filterable (price/brand) {f_drop}, unfilterable (feature/size) {u_drop}, of {len(trap)} fails.")
        neg = [v for v in S if qs[v["query_id"]]["class"] == "negation"]
        if neg:
            lines.append(f"Negation survival (excluded thing shows up anyway): {sum('negation' in v['violated'] for v in neg) / len(neg):.0%} of {len(neg)} results.")
        zero = [qid for qid in {v["query_id"] for v in S}
                if not any(v["verdict"] == "PASS" for v in S if v["query_id"] == qid and int(v["page_position"]) <= 10)]
        lines += [f"Zero-hit queries (0 passes in the top 10): {len(zero)}: " + ", ".join(qs[q]["query"] for q in sorted(zero, key=int)), ""]
    open(P("findings.md"), "w").write("\n".join(lines))
    print("\n".join(lines))


# ---------------------------------------------------------------- status
def status():
    qs, rows, labels, vs = queries(), read("results.csv"), read("labels.csv"), read("verdicts.csv")
    rw = {r["query_id"]: r for r in read("rewrites.csv")}
    got_rw = {r["query_id"] for r in rows if r["surface"] == "llm_rewrite"}
    todo = [r for qid, r in rw.items() if qid not in got_rw and not rewrite_is_identical(r)]
    print(f"llm_rewrite: {len(got_rw)}/{len(rw)} core queries ({sum(rewrite_is_identical(r) for r in rw.values())} reuse the original page)")
    for r in todo[:20]:
        print(f"  q{r['query_id']}: {r['url']}")
    for surface in ["shopee_app_search"]:
        got = {r["query_id"] for r in rows if r["surface"] == surface}
        print(f"{surface}: {len(got)}/{len(qs)} queries collected")
        core = [q for q in qs if qs[q].get("core") == "yes"]
        print(f"  core set: {sum(q in got for q in core)}/{len(core)}")
        missing = [q for q in core if q not in got] or [q for q in qs if q not in got]
        if missing:
            print("  next to collect: " + " | ".join(qs[q]["query"] for q in missing[:5]))
    print(f"labels: {sum(1 for l in labels if l['your_verdict'].strip())}/{len(labels)} filled")
    print(f"verdicts: {len(vs)}/{len(rows)} result rows judged")


if __name__ == "__main__":
    a = sys.argv[1:] or ["status"]
    model = a[a.index("--model") + 1] if "--model" in a else "sonnet"
    limit = int(a[a.index("--limit") + 1]) if "--limit" in a else None
    {"ingest": ingest, "chatgpt": lambda: chatgpt(model), "sample": sample, "judge": lambda: judge(model, limit),
     "agree": lambda: agree(a[1] if len(a) > 1 and a[1].endswith(".csv") else "labels.csv"), "pull2": pull2, "analyze": analyze, "status": status}[a[0]]()
