# Rubric amendments for v2 (2026-12-04)

RUBRIC.md is the July contract and stays unedited. These changes apply to v2. All were made before any v2 data was collected.

1. **Scope cut from 200 queries to 50**, so the study fits one weekend. Only the seven strict-rule classes are kept:
   filterable-control 10, mixed-filter-trap 10, unfilterable-attribute 8, negation 8, spec-variant-trap 6, local-sea 5,
   typo-colloquial 3. Dropped: comparative (needs the anchor prices filled), implicit-intent and graceful failure
   (different scales). Reason: the original queries.csv was lost; the rubric survived.
2. **Second surface added: the Shopee app inside ChatGPT** (launched for Singapore on 22 June 2026, sea.com/news/406).
   Same 50 queries, top 10 products ChatGPT shows, judged by the same rules. Ads do not apply to this surface.
3. **Collection is logged in.** Checked 2026-12-04: shopee.sg shows a Login Required page to logged-out visitors on search.
   So results may be personalised. Control: one account, all captures within one day, the date stated in the write-up.
4. **review_count stays removed** (July finding: the SG results card does not show it). Rating and sold count are captured.
5. **The judge reads listing text, plus the thumbnail for the negation class** (RUBRIC.md section 6: for negation the
   thumbnail decides). Changed 2026-12-04 before any judging, after the first live capture showed why: for
   `phone case, not clear`, several grid listings never say clear in the title but plainly show a clear case in the picture.
   Other classes stay text-only. Judge prompt `judge-v2.2-2026-12-04`.
6. **Judge validation uses 8 query captures (102 pairs), seed 20261204**, instead of 20 (200). Stratified: 2 captures from
   each of 4 core query types (control, mixed, negation, detail); core queries only; a rewrite page that reuses the
   original is not sampled twice. Changed from 10 random captures on 2026-12-04, before any judging. The bar is unchanged:
   below ~90% raw agreement, the judge is not fit to publish. Both raw agreement and Cohen's kappa are reported.
7. **The judge runs on Claude Sonnet via the Claude Code CLI**, prompt version `judge-v2.2-2026-12-04` in sse.py (v2.2 adds thumbnails for negation, item 5).
   v2.0 to v2.1 (pre-data, found on a synthetic test): a feature that the listing never mentions is UNJUDGEABLE, not FAIL,
   which is what RUBRIC.md section 5 already says.
8. **Shop-banner ads count as sponsored.** Shopee shows a sponsored shop banner (marked Ad) above the result grid, with
   that shop's products. These are tagged `sponsored` and count in as-seen precision, not in organic precision.
   Extractor v3.2 detects them as products placed above the Search result for heading.
9. **Core set cut to 20 queries (2026-12-04, Sai's call, before any judging; 1 query collected).** Four classes, 5 each:
   filterable-control (1, 3, 5, 6, 10), mixed-filter-trap (11, 12, 14, 16, 17), negation (29, 30, 32, 33, 36), and
   unfilterable attribute or spec variant (21, 22, 37, 38, 40). Marked `core=yes` in queries.csv. local-sea and
   typo-colloquial are out of the core. The other 30 queries stay in queries.csv as a pre-written extension, so adding
   them later is not cherry-picking. Per-class numbers on 5 queries are reported as indicative only.
10. **Second surface changed from Shopee-in-ChatGPT to an LLM query rewrite (2026-12-04, before any judging).** The Shopee
   app in ChatGPT connected but would not open on Sai's free ChatGPT account, so that surface could not be collected.
   Replacement: Claude Sonnet rewrote the 20 core queries in one call (prompt in this session, version
   `rewrite-v1-2026-12-04-sonnet`) into a keyword plus a minPrice/maxPrice filter, from the query text only, before any
   rewritten search was run. Frozen in rewrites.csv; no hand edits. 8 rewrites change nothing a search engine sees
   (same words, no filter), so those reuse the original page; 12 are captured fresh. Surface name `llm_rewrite`.
   Results are reported on all 15 unfilterable queries and on the 12 changed ones separately.
11. **Judge v2.2 failed validation; v2.3 written (2026-12-05).** v2.2 agreed with Sai's 102 hand labels on 76 of 102 (74.5%, Cohen's
    kappa 0.51), below the 90% bar (file agreement-judge-v2.2.txt, verdicts kept in verdicts-judge-v2.2.csv). Sai ruled on three gaps
    the disagreements exposed: (1) a negation query with a listing that is silent on the excluded thing is UNJUDGEABLE, never PASS;
    (2) frosted, translucent or semi-transparent counts as clear; (3) a bundle that includes the product passes. A fourth fix (a title
    that says noise cancelling satisfies an ANC constraint) was added by Claude. Prompt `judge-v2.3-2026-12-05`. Sai's 102 labels were
    not changed (locked copy: labels-locked-before-judge.csv). Because v2.3 was tuned on those 102 rows, agreement on them is
    optimistic: the figure to publish comes from a fresh blind batch of about 40 rows (labels2), labelled before v2.3 is scored on it.
