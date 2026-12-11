# Shopee search eval

Does Shopee Singapore's search understand what a shopper types? This repo holds a small, documented evaluation of that question: the queries, every captured result, the grading rubric, an AI judge, my own blind labels, and the numbers that come out.

## What was done

I ran 20 real shopper queries on shopee.sg on 4 December 2026, each one twice: once exactly as typed (surface `shopee_app_search`), and once rewritten by an AI into a cleaner query (surface `llm_rewrite`, rewrites frozen in `rewrites.csv`). Results were captured by hand from my own logged-in browser with a DevTools snippet (`extract.js`), not by a crawler.

An AI judge (Claude Sonnet, prompt version judge-v2.3) graded each of the 514 results as PASS, FAIL or UNJUDGEABLE against what the query asked for, using the rules in `RUBRIC.md` and `RUBRIC-v2-AMENDMENTS.md`. Precision@10 is the share of the first 10 organic results that pass, with UNJUDGEABLE left out.

To check the judge, I labelled 168 results myself without seeing its answers: 102 in batch 1 (used to tune the judge prompt) and 66 in batch 2 (the real blind test). The predictions, each with what would prove it wrong, were written down and signed in `HYPOTHESIS.md` on 4 December 2026, the day of collection.

## What came out

On the search box as typed, queries whose constraint Shopee can filter on (brand, price, category) scored 100% precision@10 (n=50 results), while queries with a constraint it cannot filter on (a spec, a variant, a negation such as without a mic) scored 54% (n=123).

Sponsored results scored 22% (n=58) against 67% for organic results (n=173).

The AI rewrite lifted organic precision@10 from 67% to 71%, and price-constraint failures fell from 15 to none.

Three queries had zero passing results in the top 10 on both surfaces, including sony a7 iv body only and ps5 slim disc edition. A recheck on 11 December found the PS5 Slim disc version is listed on Shopee, so that zero is a search failure, not a missing product.

Full numbers by query class are in `findings.md`.

## How far to trust the judge

On the 66 blind batch 2 results, the judge and I agreed 69.7% of the time (Cohen's kappa 0.50), below the 90% bar the rubric sets. On rereading the 20 disagreements, 15 looked like my own labelling slips, 4 were unclear, and 1 was a judge error. Accepting those slips would give 92.4%, but that judgement was made after seeing the judge's answers, so it is post-hoc and reported as such. `labels-locked-before-judge.csv` is the batch 1 file as it stood before the judge ran.

## Limits

This is 20 queries on one day from one account in Singapore, so it shows where search breaks, not how often across all of Shopee. Results can change with time, location and account history.

## Files

| File | What it holds |
|---|---|
| `queries.csv` | The 50 planned queries, their class and constraints (20 were run) |
| `rewrites.csv` | The AI rewrite of each query and its search URL |
| `results.csv` | Every captured result: position, sponsored or organic, title, price, rating, URL |
| `verdicts.csv` | The judge's verdict and reason for each result |
| `labels.csv`, `labels2.csv` | My blind labels, batch 1 and batch 2 |
| `RUBRIC.md`, `RUBRIC-v2-AMENDMENTS.md` | Grading rules |
| `HYPOTHESIS.md` | The signed prediction, written before collection |
| `sse.py` | Ingest, judge, agreement and analysis in one script |
| `extract.js` | The browser snippet used to capture a results page |
| `findings.md` | Auto-generated numbers |
| `case-study/index.html` | The written case study |
| `RUNBOOK.md` | How to rerun the whole thing |

Product thumbnails used by the judge are not included. Product titles and prices belong to their sellers and are included only as evidence for the evaluation.
