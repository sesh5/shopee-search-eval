# Hypotheses, written before collection

Scored on the core set of 20 queries (`core=yes` in queries.csv). The other 30 are an optional extension, fixed in advance.

DRAFT by Claude, 2026-12-04. Sai: edit anything you disagree with, then sign at the bottom.
Once you have signed, do not change this file. If a hypothesis turns out wrong, the case study says so.

Where these come from: the July 2026 four-query pilot (see RUBRIC.md change log). `nintendo switch` scored 10/10.
`phone case, not clear` scored 0/10. `wireless earbuds under $50 with active noise cancelling` ranked a S$206.70
Sony third. Four queries make a spot check, not a result, so each hypothesis below says what would prove it wrong.

## H1. Shopee's search box handles what filters can express, and fails what they cannot

Prediction: organic precision@10 is at least 85% on the 5 filterable-control queries and at most 50% on the
15 queries with an unfilterable constraint (core set of 20).
Wrong if: the gap between the two is under 20 points. That would mean the language layer does real work.

## H2. Shopee's search box ignores a price typed into the query

Prediction: on the 5 mixed-filter-trap queries, results break the typed price at least as often as they break
the feature. The price filter works only when clicked.
Wrong if: price violations are under half of feature violations. That would mean Shopee parses price from text.

## H3. Negation fails on Shopee's search box

Prediction: on the 5 negation queries, the excluded thing appears in more than 50% of the top 10.
Wrong if: under 25%.

## H4. A cheap AI layer that rewrites the query fixes most of the gap

(Replaces the ChatGPT comparison: the Shopee app in ChatGPT would not open on a free account, 2026-12-04.)
The fix tested: Claude rewrites each query once, before any rewritten search is run, into search words a seller would
put in a title plus a price filter (rewrites.csv, frozen). The same Shopee search box then runs the rewritten search.
Prediction: on the 15 queries with an unfilterable constraint, precision with the rewrite beats the original search
by at least 20 points.
Wrong if: under 10 points, or the rewrite does worse. Then the problem is the listings (sellers never state the
attribute), not query understanding, and the recommendation flips to seller-side attribute tagging.

## H5. Ads are less relevant than organic results

Prediction: sponsored precision is at least 15 points below organic precision on the search box.
Wrong if: the gap is under 5 points, or ads score higher.

Signed (Sai, date and time): _________Sai Eshwar 04/12/2026___________
