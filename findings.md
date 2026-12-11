# Findings (auto-generated 2026-12-10 16:02, judge-v2.3-2026-12-05)

## llm_rewrite

- Organic precision@10: 71% (n=177)
- As-seen precision@10 (ads included): 58% (n=182)
- Precision@3 as seen: 34% (n=53)
- Sponsored results only: 31% (n=48)
- HEADLINE: filterable control 98% (n=49) vs queries with an unfilterable constraint 60% (n=128)
- UNJUDGEABLE rate: 10% (rubric cap 25%)

| class | precision@10 organic |
|---|---|
| filterable-control | 98% (n=49) |
| local-sea | n/a |
| mixed-filter-trap | 67% (n=36) |
| negation | 76% (n=50) |
| spec-variant-trap | 11% (n=28) |
| typo-colloquial | n/a |
| unfilterable-attribute | 86% (n=14) |

Constraint types violated most often: category 61, negation 15, brand 9, variant 7, feature 5

Mixed-filter trap, which constraint gets dropped: filterable (price/brand) 5, unfilterable (feature/size) 1, of 15 fails.
Negation survival (excluded thing shows up anyway): 22% of 69 results.
Zero-hit queries (0 passes in the top 10): 4: logitech keyboard with quiet keys, rice cooker under $60 with stainless steel inner pot, sony a7 iv body only, ps5 slim disc edition

## shopee_app_search

- Organic precision@10: 67% (n=173)
- As-seen precision@10 (ads included): 50% (n=177)
- Precision@3 as seen: 19% (n=54)
- Sponsored results only: 22% (n=58)
- HEADLINE: filterable control 100% (n=50) vs queries with an unfilterable constraint 54% (n=123)
- UNJUDGEABLE rate: 12% (rubric cap 25%)

| class | precision@10 organic |
|---|---|
| filterable-control | 100% (n=50) |
| local-sea | n/a |
| mixed-filter-trap | 61% (n=38) |
| negation | 61% (n=46) |
| spec-variant-trap | 12% (n=25) |
| typo-colloquial | n/a |
| unfilterable-attribute | 86% (n=14) |

Constraint types violated most often: category 59, negation 31, price 15, feature 15, variant 6, brand 5, size 3

Mixed-filter trap, which constraint gets dropped: filterable (price/brand) 16, unfilterable (feature/size) 16, of 27 fails.
Negation survival (excluded thing shows up anyway): 48% of 65 results.
Zero-hit queries (0 passes in the top 10): 3: rice cooker under $60 with stainless steel inner pot, sony a7 iv body only, ps5 slim disc edition
