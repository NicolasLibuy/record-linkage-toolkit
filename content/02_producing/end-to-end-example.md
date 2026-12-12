# 2.9 The whole pipeline, end to end

Chapters 2.2 to 2.8 took one step at a time, stopping to explain each decision.
This chapter runs all of them in one pass, so you can see the shape of a complete
linkage and copy it as a starting point.

The notebook is [The whole pipeline, end to end](nb10-end-to-end.ipynb). It is
deliberately short. A working linkage pipeline is not a large amount of code;
what takes the time is the judgement about what goes in it, which is what the
preceding chapters were for.

## The seven steps

| Step | What happens | Chapter |
|:--|:--|:--|
| 1. Load | Read both sources as text, never letting a CSV reader infer types | 2.2 |
| 2. Prepare | Clean, standardise and phonetically encode — identically on both sides | 2.2 |
| 3. Define | Blocking rules, comparison functions, settings, `Linker` | 2.5, 2.6 |
| 4. Train | λ, then *u* by sampling, then *m* by EM | 2.6 |
| 5. Predict | Score candidate pairs, apply a threshold, cluster into entities | 2.7 |
| 6. Evaluate | Precision, recall, structural checks | 2.8 |
| 7. Export | The crosswalk, the clusters, the model, the summary | 2.7 |

That sequence does not change between projects. Everything else does.

## The run, summarised

| Item | Value |
|:--|:--|
| Sources | Synthetic health-insurance register (30,000) × social-security register (27,000) |
| Link type | `link_only`; one-to-one enforced when clustering |
| Identifying variables | Given name, first surname, second surname, sex, nationality |
| Cleaning | Uppercase, strip accents and punctuation, collapse whitespace |
| Phonetic encoding | Double Metaphone on all three name fields |
| Blocking | 4 rules, unioned → **8,855 candidate pairs** (1.1 × 10⁻⁵ of all possible pairs) |
| Comparisons | Fuzzy name comparison with a phonetic level; term-frequency adjusted |
| Estimation | λ from deterministic rules (recall = 0.5); *u* by random sampling (seed 1); *m* by EM over 3 training rules, with a floor of 0.001 |
| Threshold | 0.9 match probability |
| Result | **1,267 linked pairs**, 55,733 clusters, **0** clusters larger than two |
| Precision (95% interval) | 0.996 (0.991–0.998) |
| Recall (95% interval) | 0.280 (0.268–0.294) against all true matches; 0.67 against the blocking ceiling |
| Blocking ceiling | 0.4180 |

Three of those rows need an answer key. On your own data, replace them with estimates from clerical
review, or write "not measured".

## Making the run reproducible

This notebook trains the model again rather than loading the saved one, which makes it a useful test: does
a fresh run give the same result? It does. The *u* estimation is given a `seed`, and the scores agree with
those of the shipped model to many decimal places.

What if we had chosen another seed?

| Seed | Links at 0.9 | Correct | Precision | Recall |
|--:|--:|--:|--:|--:|
| 1 | 1,267 | 1,262 | 0.9961 | 0.2804 |
| 2 | 1,269 | 1,264 | 0.9961 | 0.2809 |
| 3 | 1,272 | 1,267 | 0.9961 | 0.2816 |
| 4 | 1,268 | 1,263 | 0.9961 | 0.2807 |

The results differ by a few links, well inside the 95% interval. They are equally valid, so do not read
anything into differences of this size.

The sample size matters more than the seed. For a rare agreement such as the same given name, where *u* is
about 0.00015, the standard error of the estimate is 82% of its value with 10,000 sampled pairs, 8% with a
million, and 4% with the five million used here.

Two habits make a linkage reproducible: **set the seed, and save the trained model** next to the code, with
the versions of the libraries used. Section 3 treats both as requirements.

## Adapting this to your own data

Five things to change, in order of how much thought each needs.

1. **The columns.** Replace the five identifying fields with yours. **If you have
   a date of birth, add it** — it is usually the single most valuable comparison
   field available, and its absence is what makes this a deliberately hard
   example. Expect substantially better results than the ones here.
2. **The cleaning.** These functions suit Latin-script names with two surnames, and they remove
   everything else. Your setting may need transliteration, different punctuation handling, or no
   accent stripping at all.
3. **The blocking rules.** Do not copy these. Design them against your own data
   and check what they lose, as [chapter 2.5](blocking.md) sets out. A match lost at
   blocking cannot be recovered later.
4. **The `recall=0.5` assumption** in the λ estimate. Justify it from a clerical
   sample, or test how much the result moves if it is wrong.
5. **The threshold.** Choose it from your error preference and your measured error
   rates, not from this notebook. A larger register needs a stricter one.

What should not need to change is the shape: prepare, block, compare, train,
predict, threshold, cluster, evaluate, document.

## What Section 2 established

Worth stating plainly, because the numbers in this section are modest and the
reasons are instructive.

**Exact methods cap out early.** Hashed identifiers reached recall 0.24 and the
best deterministic rule 0.26, because genuine matches agree exactly on a given
name only a third of the time.

**The scoring framework alone does not fix that.** Fellegi–Sunter with exact
comparison, counted exactly, did about as well as a hand-written rule: at comparable
precision it reached recall 0.25, against 0.26 for the stepwise rule.

**Fuzzy comparison helps, but modestly.** The trained Splink model reached 0.27
with no false links found, or 0.30 accepting a small precision cost.

**The limit is the identifying information.** Blocking let through only 41.8% of true matches, and it is
tempting to blame it. But scoring every pair that agrees on any one name raised recall only from 0.280 to
0.295. Errors in this data cluster by record: 1,994 of the 4,500 true matches agree on no name at all, and
nothing in the remaining fields can make up for that.

**And the error is differential.** At the 0.9 threshold, recall is more than three times higher for the
longest given names than for the shortest, and lower still for records with no given name, sex or
nationality recorded. The headline rate conceals it.

Those five findings are specific to this dataset — one with no date of birth and
heavily corrupted names. What generalises is the method that produced them:
measure at every stage, attribute losses to the stage that caused them, and check
whether the losses fall evenly.

Section 3 turns those measurements into something publishable.
