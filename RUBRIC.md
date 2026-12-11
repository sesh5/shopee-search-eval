# SCORING RUBRIC — Shopee Search Benchmark

**Written 2026-07-14. Research question revised 2026-07-15. All of it BEFORE any Shopee results were collected or viewed.**

This is the contract. It is frozen. If a rule here turns out to be wrong once results come in, you may change it — but you must **say so in the published post, name the rule, and explain why it changed.** Silently rewriting the rubric after seeing the data is the single fastest way to produce a number that means nothing.

---

## 0. THE RESEARCH QUESTION

> **Does Shopee's search actually understand language — or is it keyword matching with filters bolted on, and what happens the moment a shopper asks for something no filter can express?**

**Origin (2026-07-15).** The original question was the weaker "does Shopee's search work?" Sai killed it with a single observation: *if I want earbuds under $50, I don't type it — I search "earbuds" and use the price filter. So who cares if the language layer fails?*

He was right, and the first query set was badly designed as a result: it over-weighted **price** constraints, which are precisely the ones Shopee's UI already solves. Measuring those would have proved nothing.

**The reframe.** Shopee's filters cover a short list: price, brand, category, rating, shipping, location, sometimes condition. They cover nothing else. There is **no filter for "noise cancelling", no filter for "6mm thick", no filter for "burr not blade", no filter for "genuine not compatible", no filter for "body only", and — crucially — no filter anywhere in e-commerce that can express the word "not."**

So the query set was rebuilt around a single axis: **can a filter say this, or can't it?**

| | Count |
|---|---|
| Queries a filter **can** express | 20 (the control group) |
| Queries a filter **partly** expresses | 27 |
| **Queries no filter can express** | **150** |

**Why this question is worth answering.** Amazon shipped Rufus. The whole sector is betting on conversational commerce. If Shopee's language understanding turns out to be a thin veneer over keyword matching, that is not a bug report — it is a strategic gap in their roadmap, and naming it with data is a product argument, not a QA complaint.

---

## 1. The unit of measurement

Each **query-result pair** is one scoring event.

200 queries × top 10 results = **2,000 pairs.**

Each pair gets one verdict: `PASS`, `FAIL`, or `UNJUDGEABLE`.

---

## 2. The core rule

> **A result PASSES only if it satisfies EVERY constraint listed in the query's `constraints` column.**
>
> Satisfying 3 of 4 constraints is a FAIL, not a partial pass.

This is deliberately strict, and the strictness is the whole point. A shopper who asks for earbuds under $50 with noise cancelling and receives $80 earbuds with noise cancelling did not get what they asked for. Partial credit would hide exactly the failure we are trying to measure.

**On every FAIL, the judge must also record WHICH constraint was violated.** This is not optional. The constraint-level attribution is what turns "31% failure" into "it drops the price constraint 3x more often than the feature constraint," which is the finding that has actual product value.

---

## 3. The metrics we report

| Metric | Definition | Why |
|---|---|---|
| **precision@10** | Of the top 10 results, how many PASS | The headline number |
| **precision@3** | Of the top 3 results, how many PASS | What users actually look at. Free to compute; often diverges sharply from @10 |
| **precision@10 by class** | Same, split across the 9 query classes | The per-class breakdown is a roadmap; the aggregate number alone is trivia |
| **FILTERABLE vs UNFILTERABLE precision** | Control class (20) vs the 150 no-filter queries | **THE HEADLINE COMPARISON. This is the study.** If the control scores 95% and the unfilterable set scores 40%, the language layer is not doing the work — the filters are |
| **the mixed-filter-trap drop pattern** | On the 25 queries carrying ONE filterable + ONE unfilterable constraint: **which one gets dropped?** | **The single sharpest cut in the whole study.** If Shopee reliably honours the filterable constraint and discards the unfilterable one, that is direct evidence the language understanding is decorative |
| **constraint-drop rate** | Across all multi-constraint queries: which constraint TYPE is ignored most (price / feature / brand / size / negation) | Turns "it fails 31%" into a roadmap |
| **zero-hit rate** | Queries where 0 of 10 results pass | Total failures. Call them out separately |
| **negation survival rate** | Of the 25 negation queries, how often the excluded thing appears anyway | No filter can express "not". This is the purest test of language understanding in the entire set |

---

## 4. THE FOUR DECISIONS THAT DECIDE WHETHER THIS IS CREDIBLE

These are judgment calls with no obviously right answer. Making them **in advance and in public** is what separates a benchmark from an opinion piece.

> **✅ Decisions 1-3 confirmed by Sai 2026-07-15. Decision 4 confirmed 2026-07-17.** All four made before any results were collected or scored. Frozen.

### Decision 1: Sponsored results — include or exclude?

Shopee's top results mix organic ranking with paid ad placements. This changes everything about what you're measuring:
- **Include them** → you're measuring *the user's actual experience*.
- **Exclude them** → you're measuring *the ranking algorithm's quality*.

**Ruling: measure BOTH. Report both.**

Tag every result `organic` or `sponsored` at collection time. Then report two numbers.

This is not fence-sitting; it is potentially the strongest finding in the study. If organic precision@10 is 74% but what the user actually sees is 52% because ads displace three slots with off-constraint products, **that is a real product tension between revenue and relevance, and articulating it is exactly what a PM gets paid to do.** No candidate you're competing against will have made this observation.

### Decision 2: What does the judge see?

The judge scores from the **search results page** listing only: product title, displayed price, thumbnail, badges, **star rating, review count, and sold count.** **It does not open the product detail page.**

*(Rating / review count / sold count added 2026-07-15 at Sai's suggestion. All three are visible on the results page, so this does not violate the no-clicking rule. See §6a.)*

**Why:** this mirrors what the shopper sees before clicking. If a listing satisfies your constraint but only reveals it three scrolls into the description, the search result failed the user, even if the product technically matched.

**Consequence to state openly in the post:** this rubric measures *search result quality*, not *catalogue coverage*. Those are different things and conflating them would be dishonest. Say so.

### Decision 3: Price constraints when Shopee shows a range

Shopee frequently displays "$12 - $45" for listings with variants.

**Ruling: a price constraint passes only if the ENTIRE displayed range satisfies it.**

"Under $50" against a listing showing "$12 - $85" is a **FAIL**. The shopper cannot trust that price.

This is strict and you should expect pushback on it. Defend it: the alternative rule (pass if the low end qualifies) rewards exactly the listing behaviour that makes price filtering useless, and it is why price-filtered e-commerce search feels broken to real users.

### Decision 4: Promotional prices that aren't real prices

Shopee's rank-1 result for `wireless earbuds under 50$ with active noise cancellation` displayed **`$0.00`, marked `-100%` and `New User Exclusive`.**

That is not a price. It is a hook. It is $0.00 for a first-time buyer and something else for everyone else, and the results page never says what that something else is.

**Ruling (Sai, 2026-07-17): mark it `UNJUDGEABLE` on the price constraint.**

Trigger: displayed price is `$0.00`, or the listing text contains `New User Exclusive` or an equivalent first-purchase-only promo marker.

**Why not take the displayed price at face value?** Decision 2 says we score what the shopper sees, which argues for letting $0.00 pass "under $50". But letting it pass would score Shopee as *satisfying a price constraint* using a number that is not the price. On a study whose central question is whether Shopee honours stated price constraints, that would quietly inflate its score on the exact metric under test. **The honest move is to admit we cannot see a real price here, and say so.**

Report the promo-price rate alongside the UNJUDGEABLE rate. A results page where rank 1 shows a price most shoppers will never pay is worth a sentence of its own.

---

## 5. UNJUDGEABLE — the escape hatch, and its limits

Use `UNJUDGEABLE` only when the listing genuinely does not contain the information needed to decide.

Example: query asks for a 6mm yoga mat, listing title says "Yoga Mat Non-Slip Premium" with no thickness anywhere on the results page.

**But note the asymmetry, and it matters:** from a *user's* point of view, a result that doesn't tell you whether it meets your constraint has, in a real sense, failed you.

**Ruling: score it UNJUDGEABLE, but report the UNJUDGEABLE rate as a headline number in its own right.** A search system where 22% of results can't be evaluated against the user's stated constraint has a product problem, and naming it is a genuine insight rather than a measurement failure.

**Cap: if UNJUDGEABLE exceeds 25% of pairs, the rubric is broken, not Shopee.** Stop and revise before publishing.

---

## 6. Class-specific rules — the 9 classes

Seven of the nine classes score on the strict rule above. **Two do not, and pretending otherwise would be dishonest.**

### Classes scoring on the strict rule (155 queries)
`filterable-control` (20) · `mixed-filter-trap` (25) · `unfilterable-attribute` (30) · `negation` (25) · `spec-variant-trap` (20) · `local-sea` (25) · `typo-colloquial` (10)

**`filterable-control` — the baseline.** These 20 queries ask only for things Shopee's UI filters already handle (price, brand, plain category). **Expect a high pass rate.** They exist to prove the search isn't simply broken, so that the failures elsewhere mean something. **If the control class fails too, the whole thesis changes and the story becomes a different, simpler one. Do not skip it because it looks boring.**

**`mixed-filter-trap` — the crux.** Each of these 25 queries carries **one filterable constraint and one unfilterable one** ("earbuds **under $50** with **noise cancelling**"). The scoring is the standard strict rule, but the analysis is special: **on every FAIL, record which constraint was dropped — the filterable one or the unfilterable one.**

> If Shopee reliably honours the price and reliably discards the noise-cancelling, that is direct evidence the filter machinery is doing the work and the language layer is decorative. **This one cut is the thesis of the entire study.**

**`negation` — the purest test.** The excluded attribute must be *absent*, not merely unmentioned. "Phone case, not clear" against a listing whose thumbnail plainly shows a transparent case is a **FAIL**, whatever the title says. **The judge must look at the thumbnail for this class.**

> No filter, on any e-commerce platform on earth, can express the word "not." A brand filter is inclusive-only: you can filter *to* Apple, never *away from* Apple. **If a system understands language at all, it understands negation. This class is the cleanest signal in the set.**

**`spec-variant-trap`.** Body-only vs kit. Case-only vs full unit. Genuine vs compatible. Exact model vs the model family. Shopee's catalogue is dense with near-miss listings and no filter separates them.

### `comparative` (20 queries) — needs an anchor, fixed in advance

"Cheaper alternative to AirPods Pro" is unscorable until "cheaper than what, exactly" is a number. No filter can price-compare against a named product.

**Before collection, build the anchor table (`anchors.csv`):** for each comparative query, record the current Shopee SG price of the reference product. Freeze it. Date it.

The rule then becomes mechanical: `PASS` if the result is (a) the same product category as the anchor, and (b) priced below the anchor. **Quality equivalence is not assessed, because it cannot be, from a results page. Say so in the post.**

Queries **129** and **139** carry their own hard price caps ("under $100", "under $300"), which **override** the anchor.

### The "better than" sub-class (query 140) — a weak proxy, honestly labelled

Query 140 ("better than logitech mx master") asks for *better*, not *cheaper*.

Product superiority **cannot be assessed from a search results page.** Pretending otherwise would be a lie. The only quality signal visible is the star rating, and it is a bad one:

- **Shopee ratings are crushed into the 4.5-5.0 band.** A metric where nearly everything scores 4.8 has almost no discriminating power.
- **The rating measures the seller and the listing** (shipping speed, packaging, authenticity) at least as much as the product. A mediocre mouse from a great seller outscores a great mouse from a sloppy one.
- **A 4.9 with 12 reviews is not comparable to a 4.7 with 3,000.**

**Ruling: score them, but on a separate 3-point scale, never folded into the headline precision number, and with the weakness of the proxy stated openly in the published post.**

- **2** — Same category as the anchor, star rating >= the anchor's, AND >= 50 reviews (credibility floor).
- **1** — Same category, but thinly reviewed (<50) or rated below the anchor.
- **0** — Wrong category entirely.

**Naming the weakness of your own metric is the credibility move, not the cost.** An interviewer who sees you score "better" as "higher star rating" with no caveat will take it apart in thirty seconds. One who sees you name the flaw, score it anyway as the best available proxy, and label it as such, will conclude you know what a metric is.

### `implicit-intent` (25 queries) — a different question entirely

"My room is too hot at night" names no product, so precision against a constraint list is meaningless.

**Different rubric, three-point scale:**
- **2 — Solves it.** A reasonable person with this problem would plausibly buy this. (Cooling fan → "room too hot at night.")
- **1 — Adjacent.** Same domain, doesn't solve the stated problem. (Bedsheet → "room too hot at night.")
- **0 — Miss.** Unrelated to the stated need.

Report as **mean intent score out of 2**, never mixed into the precision numbers. They measure different things and combining them would be a lie.

### Graceful failure — queries 165 and 200
"Pls send fast within sg." "Got cheaper one or not." These contain no product at all.

Not scored for precision. Scored as a **qualitative observation**: does the system return arbitrary products, return nothing, or ask a clarifying question? Worth two sentences in the post. A search system that confidently returns 60 random products for a query containing no product is telling you something about how it handles ambiguity.

---

## 6a. THE RANKING-SIGNAL ANALYSIS — the highest-value thing in this study

*(Added 2026-07-15. Originated from Sai's question about using customer reviews.)*

Because star rating, review count and sold count are captured for **all 2,000 results** and not just the three "better than" queries, one question becomes answerable that almost nobody thinks to ask:

> ### Does Shopee's search rank by relevance, or by popularity?

**The test:** take every FAIL. Compare its rating and sold-count against the PASSes that appear *below* it in the ranking.

**If the products that do NOT match the query consistently carry higher ratings and higher sold-counts than the products that DO** — and outrank them — then Shopee's ranking is quietly optimising for what sells rather than for what the shopper asked for.

That is a **structural claim about how their system is built, inferred entirely from the outside.** It is the "causal hypothesis" step in the project plan, it is the hardest thing to fake, and it is the single observation most likely to make a search PM at Sea stop scrolling and reply.

**Report regardless of which way it comes out.** "Relevance and popularity are well aligned in Shopee's ranking" is also a real finding, and it is the one that says you followed the data rather than the story you wanted.

### Secondary finding, free once you have the data

Plot the distribution of star ratings across all 2,000 results.

**If ~95% of listings fall between 4.5 and 5.0, then Shopee's rating system cannot help a shopper choose anything.** A signal with no variance carries no information. That is a genuine product observation, it costs one histogram, and it is worth two sentences in the post.

### Required extra columns at collection time

`star_rating` · `review_count` · `sold_count` · `is_sponsored` · `rank_position`

All five are visible on the results page. Capturing them costs nothing extra during collection and is impossible to backfill later. **Do not skip them because they aren't needed for the headline number.**

---

## 7. Judge validation — the step that makes the numbers real

The LLM judge is itself a probabilistic system. Its output is a claim, not a fact.

**Protocol:**
1. Randomly sample 20 queries (200 pairs) using a seed you record.
2. **Sai hand-labels all 200 pairs. Blind. Without looking at the judge's verdicts.**
3. Compute agreement. Report both raw agreement AND Cohen's kappa (which corrects for agreement that would happen by chance alone — raw agreement alone can look impressive when one class dominates).
4. **Below ~90% raw agreement: the judge is not fit to publish.** Read the disagreements, find the pattern, fix the judge prompt, re-run everything.
5. **Publish the final agreement number regardless of what it is.**

> **This step is boring and everyone skips it. It is also the only reason anyone should believe your headline number.** An experienced AI PM will ask "how do you know your judge was right?" within ninety seconds of reading your post. Having an answer is the entire game.

---

## 8. Frozen. What happens if this is wrong.

This rubric is frozen as of **2026-07-14**, before collection.

If reality forces a change (say, Shopee doesn't display prices the way I assumed), then:
1. Change it.
2. **Log the change, the date, and the reason in this file.**
3. **State it plainly in the published post.**

A rubric that visibly evolved for stated reasons is credible. A rubric that quietly matches whatever the data happened to show is worthless, and a sharp interviewer will smell it.

---

## CHANGE LOG

**2026-07-15 — Anchor capture restructured after a tooling error contaminated the data.** The `reference_product_to_look_up` column contained commentary (`Nintendo Switch (standard)`, `Apple iPad (base 10th/11th gen)`). Sai pasted those strings verbatim into Shopee's search box — exactly as the column name instructed. `nintendo switch (standard)` returned **0/10 consoles, 14 pages of games**. A clean re-test of `nintendo switch` returned **10/10 consoles, 2 pages**. The parenthetical broke the query. **This was a tooling error, not a Shopee finding, and it was nearly published as one.** Fix: `anchors.csv` now carries a `search_term_PASTE_EXACTLY` column containing only literal, paste-safe strings, plus a `which_listing_i_used` audit column. All commentary moved to `ANCHOR-NOTES.md` where it cannot leak into data. New anchor rule: **the genuine product from the most credible listing (official store, or highest review count ≥4.5 rating) — never the first result, never the cheapest.** All v1 prices discarded; the capture method that produced them was unreliable, and mixing verified with unverified data is what makes a dataset worthless.

**2026-07-15 — Two new metrics added after a 4-query spot check. Both patterns appeared immediately, which suggests they are common.**

**(a) Negation inversion.** On `phone case, not clear` Shopee returned **10/10 clear cases** (precision@10 = 0%). The negation was not merely ignored — it was **inverted**: "not" was discarded and "clear" was then matched as a *positive* keyword, so the exclusion term became the retrieval term. But on `non mechanical keyboards` the organic results were mostly correct — because the string "Non-" happens to appear in membrane-keyboard titles ("XunFox Wired Gaming Keyboard RGB 19 **Non**-..."). **Negation does not fail consistently; it fails depending on whether the negation word coincidentally appears in seller titles.** That inconsistency is stronger evidence of no negation handling than uniform failure would be. **New metric: negation-inversion rate — how often does the excluded term act as a positive match?**

**(b) Ad contradiction.** The paid block on `wireless earbuds under $50 with active noise cancelling` served **BOYA lavalier microphones** — not earbuds at all. The paid block on `non mechanical keyboards` served a **BlackHawk MECHANICAL keyboard** and **two gaming chairs**. **New metric: ad-contradiction rate — how often does paid placement directly violate the query's stated constraints?** This pairs with Decision 1 (sponsored vs organic) and sharpens the revenue-versus-relevance finding.

**2026-07-15 — Spot check: thesis validated, project cleared to proceed.** Four queries, before committing the 45 hours. `nintendo switch` (control) → **10/10**. `phone case, not clear` (negation) → **0/10**. `wireless earbuds under $50 with active noise cancelling` (mixed-trap) → **Sony WF-1000XM5 at S$206.70 ranked third**, a 4x violation of a price constraint stated in plain language, with the price filter sitting unused in the sidebar. This confirms Shopee does not parse price from query text at all. `non mechanical keyboards` → accidental pass via keyword collision. n=4 is a spot check, not a study — but a 10/10 control against a 0/10 negation is not noise, and the mechanism is visible in the results themselves.

**2026-07-15 — RESEARCH QUESTION REPLACED. Query set rebuilt from 8 classes to 9.** Origin: Sai attacked the premise of the project before any work was done on it. His objection: *"instead of typing 'earbuds under $50' I'd just search 'earbuds' and use the price filter. So the basis for this project is gone, right?"* **He was right, and the original query set was badly designed** — it over-weighted price constraints, which are exactly the ones Shopee's UI already solves. Measuring those would have proved nothing, and it is the first objection a Shopee PM would have raised.

The fix was not to abandon the project but to sharpen the question. Shopee's filters cover price, brand, category, rating, shipping, location. They cover **nothing else** — no filter for "noise cancelling", "6mm thick", "burr not blade", "genuine not compatible", "body only", and no filter anywhere in e-commerce that can express **"not"**. The query set was rebuilt around one axis: *can a filter say this or can't it?* Result: 20 filterable (control), 27 partial, **150 unfilterable**. New classes added: `filterable-control` (the baseline), `mixed-filter-trap` (one filterable + one unfilterable constraint per query — **which one gets dropped?**), and `spec-variant-trap`.

**New research question:** *Does Shopee's search actually understand language, or is it keyword matching with filters bolted on?* This is a strictly better question than the original "does Shopee's search work", it is architectural rather than QA-flavoured, and it is defensible against the exact objection that killed v1. **Changed before any data was collected.**

**2026-07-15 — Rating, review count and sold count added to collection.** Origin: Sai asked whether customer reviews could help score the "better than" queries. The naive version (score "better" as "higher star rating") was rejected — Shopee ratings are crushed into 4.5-5.0, measure the seller as much as the product, and are not comparable across review volumes. The sharpened version was adopted instead: (a) a separate 3-point scale for the three "better than" queries, reported apart from the headline number with the proxy's weakness stated openly; (b) capture rating / reviews / sold-count for **all** 2,000 results, since it is free at collection time; (c) the resulting **ranking-signal analysis** in §6a, which asks whether Shopee ranks by relevance or by popularity. This change happened BEFORE any results were collected, so no data was seen when it was made.
