# Shopee Search Eval v2: runbook

Written before collection started. Two things changed after: the ChatGPT surface was dropped and replaced by an AI rewrite of each query (rewrites.csv), and 20 of the 50 queries were run (the core set).

Question: does Shopee's search understand what shoppers type, and does Shopee inside ChatGPT do better?
Files: `queries.csv` (50 queries), `RUBRIC.md` (July contract) + `RUBRIC-v2-AMENDMENTS.md`, `HYPOTHESIS.md` (sign before collecting),
`extract.js` (browser snippet), `sse.py` (everything else).

## One-time setup (2 minutes)

1. Chrome, log in to shopee.sg.
2. Open DevTools (Cmd+Option+I) > Sources > Snippets > New snippet. Name it `shopee`, paste all of `extract.js`, save (Cmd+S).

## Collect one query on Shopee's search box (about 1 minute each)

1. Type the query into Shopee's search box exactly as written in `queries.csv`.
2. DevTools > Sources > Snippets > right-click `shopee` > Run (or Cmd+Enter). It scrolls, prints a table and saves a JSON file to Downloads.
3. First run only: check the table. 10+ rows, real titles, and the `block` column says sponsored where you see Ad on screen.
4. After a batch: `python3 sse.py ingest` then `python3 sse.py status`.

## Collect one query on Shopee inside ChatGPT

1. In ChatGPT, use the Shopee app and type the same query.
2. Select the whole answer, copy, and save it as `chatgpt/<query_id>.txt` (for example `chatgpt/29.txt`).
3. `python3 sse.py chatgpt` turns the pasted answers into rows.

## Score

1. `python3 sse.py sample` makes `labels.csv`. Fill `your_verdict` (PASS / FAIL / UNJUDGEABLE) BEFORE you look at any judge output.
2. `python3 sse.py judge` (about 5 seconds per query, uses your Claude subscription through the `claude` CLI).
3. `python3 sse.py agree` shows raw agreement and Cohen's kappa. Under 90%: read disagreements, fix the prompt in sse.py, bump the version, delete verdicts.csv, re-judge.
4. `python3 sse.py analyze` writes `findings.md` with every headline number.
