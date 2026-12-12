# 2.8 Evaluating a linkage

Every number in this section so far was scored against a ground truth. Real data
does not come with one, and that is the central difficulty of linkage quality
assessment.

This chapter covers both halves: what evaluation looks like when labels exist,
and the four practical methods for the ordinary case where nobody knows the right
answer. The accompanying notebook is
[Evaluating a linkage](nb09-evaluation.ipynb).

## Part 1 — When you have labels

Splink evaluates a model directly against a labels column, producing a table of
every threshold with its true positives, false positives, false negatives,
precision, recall and F1, plus ROC and precision–recall curves.

The figures in this part are **in-sample**: the labels used to look at thresholds are the same
ones used to measure the error. With real labelled data, keep some of it aside and measure on the
part you did not use to choose.

```{warning}
The `truth_threshold` column in that table is in **match weight** units
(log-odds), **not** match probability. Passing it to an argument expecting
`threshold_match_probability` produces a nonsensical threshold and no error
message. Use the `match_probability` column of the same table.
```

**Read the precision–recall curve, not the ROC curve.** When non-matches vastly
outnumber matches, an ROC curve looks flattering: its false-positive rate is a
share of all the non-matches, so even a large number of wrongly accepted pairs
barely moves it. Splink computes both curves over the scored candidate pairs
(here 8,855, of which 6,974 are non-matches), so blocking has already removed
most of the imbalance. Even so, the precision–recall curve is the one that shows
the cost directly, in wrongly accepted pairs, and where the cliff is.

### Why "maximise F1" should not be a reflex

Chapter 2.1 recorded that this use case weights the two errors equally, and only that makes
maximising F1 legitimate here. Even so, there are two problems with it.

**It picks an extremely permissive threshold.** On this data recall is scarce and precision
abundant, so F1 gains by trading a lot of precision for a little recall.

**It does not really pick a threshold at all.** F1 is almost flat over a wide range: it stays
within 0.001 of its maximum for every threshold from 0.003 to 0.018. The "best" point inside that
range is decided by noise, and it moved from run to run when we trained with different random
samples.

So instead of an F1 maximum, this chapter uses a fixed **permissive threshold of 0.01** to show
what a loose setting does:

| Threshold | Accepted pairs | Correct | Precision (95% interval) | Recall (95% interval) |
|:--|--:|--:|:--|:--|
| 0.90 (chapter 2.7) | 1,267 | 1,262 | 0.996 (0.991–0.998) | 0.280 (0.268–0.294) |
| 0.01 (permissive) | 1,886 | 1,590 | 0.843 (0.826–0.859) | 0.353 (0.339–0.367) |

Treat 0.01 as a score cut-off. It does not mean that a pair has a one-in-a-hundred chance of being
a match, because the model's probabilities have not been shown to be calibrated.

Moving from 0.90 to 0.01 gains 328 true matches and admits 291 more wrong ones, so about one
accepted pair in six is wrong. That may be the right answer to "what maximises F1" and still be
the wrong answer for your use case.

**The threshold is a policy decision informed by measurement, not an optimisation.** Pick the row
of the accuracy table that matches the error preference you wrote down, and say which row you
picked.

### Read recall against the blocking ceiling

A recall figure alone silently blames the model for matches that blocking discarded. Show both,
and always with the threshold:

| | Threshold 0.90 | Threshold 0.01 |
|:--|--:|--:|
| True matches in the data | 4,500 | 4,500 |
| Reachable after blocking (ceiling 0.4180) | 1,881 | 1,881 |
| Found by the model | 1,262 | 1,590 |
| **Recall against all true matches** | **0.280** | **0.353** |
| **Recall against what blocking kept** | **0.671** | **0.845** |
| Lost at blocking | 2,619 | 2,619 |
| Lost by the model | 619 | 291 |

Giving only the first recall invites the reader to think the model is worse than it is. Giving only
the second hides a real loss.

Be careful what you conclude. Blocking loses several times more matches than the model does, so it
looks like the place to work. [Chapter 2.6](implementing-in-splink.md) tested that: scoring hundreds
of times more pairs raised recall only from 0.280 to 0.295, because most of the matches lost at
blocking agree on no name at all. Here the limit is the identifying information.

### Precision falls as files get larger

The precision measured here belongs to files of this size. True matches grow in step with the files.
Pairs of *different* people grow with the product of the two file sizes, so they grow faster. We can
see it by keeping only a random part of the people and measuring again, with the same model and
threshold:

| Share of people kept | False links per 100 true, threshold 0.5 | False links per 100 true, threshold 0.01 |
|:--|--:|--:|
| All | 1.60 | 18.62 |
| Half | 0.82 | 9.31 |
| A quarter | 0.42 | 4.67 |

Half the people, half the false links for each true one. The same arithmetic runs in the other
direction, so registers ten times larger would have roughly ten times as many. **Do not carry a
threshold, or a precision figure, from a pilot to a full register.** Measure again at full size, and
expect to need a stricter threshold or more identifying information.

## Part 2 — Is the error differential?

This question decides whether a linked dataset is safe to publish from, and it
matters more than the headline error rate.

Errors falling **evenly** across the population inflate variance and can often be
corrected for. Errors concentrated in a **particular group** bias every estimate
that compares groups. In administrative data you should expect some unevenness, and look for it.

On the bundled data, recall by subgroup with 95% intervals:

| Group | True matches | Recall at 0.90 | Recall at 0.01 |
|:--|--:|:--|:--|
| Nationality: national | 3,351 | 0.283 (0.268–0.299) | 0.353 (0.337–0.370) |
| Nationality: foreign | 927 | 0.306 (0.278–0.337) | 0.387 (0.356–0.419) |
| Nationality: **missing** | 222 | **0.126** (0.089–0.176) | **0.212** (0.163–0.270) |
| Sex: female | 2,059 | 0.292 (0.273–0.312) | 0.369 (0.349–0.390) |
| Sex: male | 2,307 | 0.282 (0.264–0.301) | 0.349 (0.329–0.368) |
| Sex: **missing** | 134 | **0.075** (0.041–0.132) | **0.194** (0.136–0.269) |

Between nationalities and between sexes the differences are small, and the intervals overlap. But
records where those fields are **missing** are found far less often. In many systems, incomplete
records belong to people who are already poorly served.

A match counts as found here only if the *correct* pair was accepted. Checking merely that a record
was linked to someone would also count links to the wrong person.

The differences by length of the given name are larger:

| Given-name length | True matches | Recall at 0.90 | Recall at 0.01 |
|:--|--:|:--|:--|
| 1–6 characters | 684 | 0.117 (0.095–0.143) | 0.171 (0.145–0.201) |
| 7–10 | 866 | 0.154 (0.131–0.179) | 0.234 (0.207–0.264) |
| 11–15 | 1,907 | 0.378 (0.356–0.400) | 0.445 (0.423–0.468) |
| 16+ | 809 | 0.397 (0.364–0.431) | 0.464 (0.429–0.498) |
| **No given name recorded** | 234 | **0.034** (0.017–0.066) | **0.197** (0.151–0.252) |

The last row is easy to lose: a table by name length silently drops the records with no name unless
you ask for them.

It would be tempting to say that short names carry less information. In this data there is a better
explanation. Most short given names here are *truncated* compound names: one record says `MARIA` and
its true partner says `MARIA JOSE`. They fail to link because the two names differ, not because they
are short. So do not conclude that people from cultures with short names are harder to link. That may
or may not be true in your registers.

The general lesson is that differences between groups have causes, and that looking at the matches
that were missed is the way to find them. Whatever the cause, **this is how a technical property of a
linkage becomes a substantive bias in a published statistic.**

### Four questions before publishing

1. **Who is missing?** Compare the characteristics of records that linked with
   those that did not.
2. **Does the linkage rate vary across the groups your analysis compares?** If it
   does, differences between those groups are partly an artefact of linkage.
3. **Which direction does the bias run?** Missed matches usually understate
   overlap; false matches usually attenuate real differences.
4. **Would your conclusion change under a different threshold?** If it would,
   report the sensitivity rather than a single number.

## Part 3 — When you have no labels

The normal case. Four methods, in rough order of cost.

### 1. Compare linked and unlinked records

The cheapest and most informative check, needing no external data at all. On the bundled data, at the
permissive threshold:

| Key fields | Status | Records | % foreign | % female | Mean given-name length |
|:--|:--|--:|--:|--:|--:|
| Both recorded | Linked | 1,767 | 21.7 | 46.8 | 12.9 |
| Both recorded | Not linked | 25,386 | 17.5 | 49.6 | 12.0 |
| Given name or first surname missing | Linked | 79 | 21.1 | 54.3 | – |
| Given name or first surname missing | Not linked | 2,768 | 18.1 | 47.6 | 10.1 |

Keep records with a missing key field separate. They are linked much less often (3% against 7%), and a
missing field is a data-collection problem with a different remedy. Some of them *do* link, so do not
describe them as impossible to link.

You can also compare the **linkage rate** by group, which needs no labels. It is not the same thing as
**recall**, which does:

| Given-name length | Linkage rate, % | Recall, % |
|:--|--:|--:|
| 1–6 characters | 3.6 | 17.1 |
| 7–10 | 4.4 | 23.4 |
| 11–15 | 7.3 | 44.5 |
| 16+ | 7.4 | 46.4 |
| No given name recorded | 5.3 | 19.7 |

The linkage rate also depends on how many people in each group are really in both registers, and it
counts wrong links as well as right ones. Here both columns show that short names do worst, so the
label-free check points in the right direction. But it hides the problem with records that have no given
name. Their linkage rate looks average, while half of their links are wrong.

One honest limitation: the records that were not linked include those whose partner was missed and those
that have **no partner at all**. On real data you cannot separate them. This check tells you where to look,
not what the error rate is.

### 2. Compare against external reference data

Where an independent source gives a known total — a census count, a published
register size, an administrative total — compare your linked count against it.
This will not identify *which* links are wrong, but it bounds the aggregate
error, which is often what a published statistic needs.

### 3. Build a gold standard on a subset

Sample pairs, have people adjudicate them, and treat the result as truth for that
sample. This gives a direct estimate of **precision**. It does not by itself give recall: a sample of
candidate pairs cannot contain the matches that blocking removed, and here those are the majority. To
estimate recall you also need to search for matches among records that were not linked.

**Sample deliberately, not at random.** A random sample of the 8,855 candidate pairs returns mostly
obvious non-matches and teaches you little. Stratify by score and over-sample where the model is
uncertain, such as the 0.3–0.9 band from chapter 2.7, where 150 of 192 pairs were genuine matches. Then
weight each stratum by its size when you calculate the overall rate. Reviewers make mistakes too, so have
some pairs judged twice and report how often the two reviewers agree.

Splink's `labelling_tool_for_specific_record()` writes a self-contained HTML page
showing one record with every candidate match, its score and a field-by-field
comparison, with buttons to record a judgement.

```{warning}
That page, like every Splink dashboard, has the **names and other values of the records embedded in it**.
On real data it is a file of personal data. Do not email it. Keep it where the registers themselves are
allowed to be, and delete it when the review is finished.
```

### 4. Plausibility checks

Internal consistency checks that need nothing external and catch a surprising
amount:

- **Structure.** In a 1:1 link no record should match several others. Chapter 2.7 found none at 0.9, but
  some at looser thresholds. Passing this check does not prove the links are right.
- **Impossible combinations.** A person linked to records implying two dates of
  birth, or a death preceding a birth.
- **Distribution.** If you expect a certain overlap and the linkage finds far less, matches are being
  missed, whatever precision says. This toolkit's own example is such a case: 15% of the health-register
  records have a partner, and about 4% are linked at 0.9.
- **Positive and negative controls.** Check the model finds records you know
  should link, and does not link records that cannot possibly match — different
  periods, disjoint populations.

### Choosing among them

| Method | Cost | Gives you | Main limitation |
|:--|:--|:--|:--|
| Linked vs unlinked profiling | Very low | Evidence on differential error | Cannot tell a missed match from no match |
| External reference totals | Low | An aggregate bound | Cannot identify individual errors |
| Clerical gold standard | High | Direct precision; recall only with a separate search among unlinked records | Sampling design is easy to get wrong |
| Plausibility checks | Low | Structural errors, quickly | Passing them does not mean correct |

Do the first and fourth always — they are nearly free. Do the third when the
output will be published or used to make decisions about individuals. Do the
second when an independent total exists.

```{warning}
**Never report a match rate on its own.** A match rate is not a quality measure.
It mixes true matches, false matches and genuine overlap into one number, and it
can be raised simply by lowering the threshold.
```

## What to record

- the threshold, in both match-probability and match-weight terms;
- precision and recall with their intervals, how they were estimated and on what sample, and whether the
  same labels were used to choose the threshold;
- recall against the blocking ceiling as well as against all true matches;
- the profile of linked and not-linked records, with records missing a key field shown separately;
- whether error is differential, across which characteristics, in which
  direction;
- structural checks and their results;
- **everything you could not measure, stated plainly.**

That last item is not a caveat to bury. A quality statement that admits what is
unknown is more useful, and more credible, than one that reports only what
happened to be measurable.

[Chapter 2.9](end-to-end-example.md) puts the whole pipeline into a single
notebook, and Section 3 turns these results into a statement fit for publication.
