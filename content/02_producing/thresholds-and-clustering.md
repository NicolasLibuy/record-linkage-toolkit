# 2.7 Thresholds and clustering

The model scores pairs. It does not decide anything. This chapter is about the
three steps that turn scores into a dataset someone can use: choosing a
threshold, grouping pairs into entities, and exporting the result.

The accompanying notebook is
[Thresholds and clustering](nb08-thresholds-and-clustering.ipynb). It loads the
model saved in [chapter 2.6](implementing-in-splink.md) rather than re-training, which is
faster and keeps every chapter on the same model.

Throughout this chapter, "match probability" means the probability produced by the fitted
model. It is useful for ranking pairs and for applying a consistent threshold, but it should
not be assumed to be calibrated: a score of 0.90 does not by itself mean that 90% of such
pairs are true matches. [Notebook 2.4.2](nb04-fellegi-sunter-by-hand.ipynb) explains why.

## Read the distribution before choosing anything

Score bands on the bundled data, with the share of pairs in each band that are
genuine matches:

| Match probability | Pairs | True matches | Share correct |
|:--|--:|--:|--:|
| < 0.001 | 6,581 | 213 | 0.032 |
| 0.001 – 0.01 | 388 | 78 | 0.201 |
| 0.01 – 0.1 | 305 | 109 | 0.357 |
| 0.1 – 0.5 | 187 | 109 | 0.583 |
| 0.5 – 0.9 | 127 | 110 | 0.866 |
| 0.9 – 0.99 | 80 | 75 | 0.938 |
| > 0.99 | 1,187 | 1,187 | 1.000 |

The distribution is strongly **bimodal**: 6,581 pairs with very low scores, 1,187 to which the
model assigns very high estimated probabilities, and about a thousand in between. That is what
you want to see. It covers only the pairs that passed blocking, so the true matches lost before
this point appear nowhere in it.

A distribution that is *not* bimodal, with a smooth spread across the range, is telling you that
the model cannot separate the two populations, and no threshold will rescue it. Look at this
before you look at anything else.

One line in that table deserves attention: the lowest band contains **213 genuine matches**. The
model scored them below one in a thousand, and they are nonetheless the same person. In that
band about 3% of pairs are true matches, far more than the scores suggest, which is a direct
sign that the scores are not calibrated. No usable threshold recovers these pairs, because their
identifying fields disagree. That is why a linkage quality statement should describe what it
cannot find as well as what it can.

## Threshold sensitivity

Sweeping the threshold shows what each setting costs:

| Threshold | Pairs accepted | True | False | Precision | Recall |
|:--|--:|--:|--:|--:|--:|
| 0.10 | 1,581 | 1,481 | 100 | 0.9367 | 0.3291 |
| 0.30 | 1,459 | 1,412 | 47 | 0.9678 | 0.3138 |
| 0.50 | 1,394 | 1,372 | 22 | 0.9842 | 0.3049 |
| 0.90 | 1,267 | 1,262 | 5 | 0.9961 | 0.2804 |
| 0.95 | 1,236 | 1,236 | 0 | 1.0000 | 0.2747 |
| 0.99 | 1,187 | 1,187 | 0 | 1.0000 | 0.2638 |

Across the whole range the choice buys 294 extra true matches at the cost of 100
false ones. That is the entire decision, in two numbers.

At 0.9 the 95% intervals are 0.991 to 0.998 for precision and 0.268 to 0.294 for recall. Where
the table shows 1.0000, read "no errors seen", not "no errors". Two more cautions apply. These
figures are in-sample, because the same labels were used to look at the thresholds and to
measure the error. And they belong to files of this size:
[chapter 2.8](evaluation.md) shows that precision at a fixed threshold falls as files grow.

**Which row you want is not a statistical question.** It is the decision recorded
in [chapter 2.1](defining-the-use-case.md):

- A false match that harms a specific person — a benefit wrongly granted or
  denied — argues for a high threshold and accepting the missed matches.
- A coverage estimate that will be corrected for error statistically may be
  better served by a lower threshold with a *measured* false-match rate.
- Only where the two errors genuinely cost the same is maximising F1 defensible.
  [Chapter 2.8](evaluation.md) shows how far that can take you, and why it is not
  a safe default.

Whatever you choose, **report the threshold with its measured error rates**. A
match count without a threshold is not a result.

## Look at the pairs the threshold is deciding

The threshold's whole effect is on the pairs near it, so look at them. From the
0.3–0.9 band on the bundled data:

| Left | Right | Probability | True match? |
|:--|:--|--:|:--|
| `LUIS LEONCIO` / `PULGAR` / `ORTEGA` | `LUIS LEUNCIU` / `PULGAR` / `ROTEG` | 0.300 | yes |
| `VIVIANADEL CARMEN` / `RAMIREZ` | `VIVIANA DEL CARMEN` / `RAMIREZ` | 0.335 | yes |
| `ALBERTINA DE LAS NIE` / `CISTERNAS` | *(missing)* / `CISTERNES` | 0.338 | yes |
| `MAXIMILIANO ALEJANDR` / `VALENZUELA` | *(missing)* / `VALENZUELA` | 0.330 | **no** |

Two things stand out.

These are not exotic cases. A missing space in `VIVIANADEL CARMEN`, a truncated
name, a handful of wrong vowels — ordinary administrative data damage. Notice
that cleaning could not fix the missing space: our standardisation collapses
extra whitespace but cannot insert any.

And of the 192 pairs in that band, **150 are genuine matches**. The model is not
confused about a random selection of pairs; it is unsure about pairs a careful
human would mostly accept. That is a strong argument for routing this band to
clerical review rather than letting a threshold decide it silently.

Splink's **waterfall chart** decomposes an individual pair's score into each
field's contribution. It is the right tool for review, because it turns "the
model said 0.62" into "the surnames agreed strongly, the given name only loosely,
and sex disagreed" — something a human can actually judge.

## From pairs to entities

A threshold gives you accepted **pairs**. Most uses need **people**.

That is not merely a matter of collecting pairs, because pairwise decisions can be
inconsistent: if A links to B and B links to C, but A does not link to C, are those records one
person or more than one? Connected-components clustering resolves this by treating all records
joined by accepted links as one cluster.

```python
clusters = linker.clustering.cluster_pairwise_predictions_at_threshold(
    df_predict, threshold_match_probability=0.9
)
```

On the bundled data at threshold 0.9: 57,000 records fall into 55,733 clusters —
54,466 of size one and 1,267 of size two.

Two things to read there.

**Most clusters hold a single record.** A person present in only one register, or
one whose match was missed. That is expected here, where the registers overlap in
4,500 people out of 57,000 records, but it does mean **a count of clusters is not
a count of matched people.**

**Clusters larger than two should not occur**, because each source holds at most one record per
person. At 0.9 there are none. The check is useful and needs no ground truth, but it does not
prove that the links are right: two wrong records can be paired one-to-one without producing an
oversized cluster. Loosen the threshold and the check starts to fail:

| Threshold | Clusters larger than two | Largest cluster |
|--:|--:|--:|
| 0.90 | 0 | 2 |
| 0.50 | 5 | 3 |
| 0.10 | 24 | 4 |
| 0.01 | 60 | 6 |

### Enforcing a one-to-one link

Connected components do not enforce a one-to-one relationship. A single wrong "bridge" link can
pull several records from the same source into one cluster. That is acceptable when groups make
sense, as in deduplication or when linking several sources. It is not when
[chapter 2.1](defining-the-use-case.md) says that each record has at most one partner. In that
case, resolve competing links explicitly. Splink accepts a link only if each record is the other's
best match with:

```python
clusters = linker.clustering.cluster_using_single_best_links(
    df_predict,
    duplicate_free_datasets=["fonasa", "suseso"],
    threshold_match_probability=0.9,
)
```

| Threshold | Method | Pairs | Correct | Precision | Recall |
|--:|:--|--:|--:|--:|--:|
| 0.90 | Connected components | 1,267 | 1,262 | 0.9961 | 0.2804 |
| 0.90 | Single best links | 1,267 | 1,262 | 0.9961 | 0.2804 |
| 0.01 | Connected components | 1,891 | 1,590 | 0.8408 | 0.3533 |
| 0.01 | Single best links | 1,820 | 1,588 | 0.8725 | 0.3529 |

At 0.9 there is nothing to resolve. At a loose threshold, one-to-one resolution removes about a
quarter of the wrong pairs and loses almost no correct ones.

Other options are a maximum-weight assignment over all pairs, a stricter threshold, another
identifying field, or clerical review of the competing links. Whichever you choose, follow the
cardinality you specified in chapter 2.1 and document it as part of the method.

## The deliverable

The linked output is a crosswalk: one row per accepted link, carrying the record
identifier from each side and the score that produced it.

It holds no names, and each institution can join it back to its own records. **It is still
personal data.** Every row says that a particular person appears in the other register, which may
itself be sensitive. Give it the same protection, access rules and retention period as the
registers it connects.

**Keep the `match_probability` column.** It lets a downstream analyst apply a
stricter threshold without re-running the linkage, and it is what an
uncertainty-aware analysis needs.

Alongside the crosswalk, ship the cluster assignment, the model JSON, and the
quality statement that Section 3 develops.

## What to record

- the threshold, in both probability and match-weight terms, and why it was
  chosen;
- the score distribution, at least as bands;
- pairs accepted, and error rates at that threshold with how they were estimated;
- the cluster size distribution, and the count of clusters larger than expected;
- how competing links were resolved, if the link is one-to-one;
- the sensitivity of your headline number to the threshold — if the conclusion
  changes across a plausible range, that belongs in the publication.

The threshold above was chosen by hand and the error rates measured against a
ground truth that real data does not have.
[Chapter 2.8](evaluation.md) addresses both.
