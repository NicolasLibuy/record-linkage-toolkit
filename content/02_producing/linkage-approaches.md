# 2.4 Linkage approaches: deterministic and probabilistic

Two records describe two people. Are they the same person? Everything in record
linkage reduces to answering that question a very large number of times, and
there are two ways to answer it.

This chapter covers both, in the order you should learn them. Deterministic rules
come first because they are simple, defensible, and a benchmark you will want
later. The Fellegi–Sunter framework comes second because it fixes the specific
things deterministic rules cannot do.

Two notebooks accompany this chapter:
[Deterministic linkage rules](nb03-deterministic-rules.ipynb) and
[Fellegi-Sunter from first principles](nb04-fellegi-sunter-by-hand.ipynb). Every
figure quoted below comes from them.

## Part 1 — Deterministic rules

A deterministic rule states in advance which fields must agree. It is a
specification you can write on one line and hand to a lawyer.

### Four kinds of rule

**Strict.** All identifying fields must be present and agree exactly. The most
conservative rule available.

**N-1.** All but one field must agree. Usually the one dropped is the field that
is most often missing or least reliably recorded.

**Non-disagreement clause.** A field is not required to agree, but is required
not to *conflict*: both present and equal is fine, either missing is fine, both
present and different is a rejection. This extracts evidence from a field without
demanding it be populated.

**Match key.** The rule is built from *fragments* of fields rather than whole
ones — the first three letters of a given name, a year of birth rather than a
full date, a phonetic code. It tolerates error in a specific, predictable place.

These can be combined into a **stepwise** design: apply the strictest rule first,
then a looser rule to whatever remains unmatched, and so on. Each pair carries a
label saying which stage produced it, so the strong and weak parts of the linkage
stay distinguishable afterwards.

### What they achieve, measured

Five rules on the bundled registers, scored against the 4,500 known matches:

| Rule | Pairs | Precision | Recall |
|:--|--:|--:|--:|
| Strict: all five fields agree | 1,063 | 1.0000 | 0.2362 |
| N-1: drop second surname from the rule | 1,197 | 0.9298 | 0.2473 |
| N-1 + non-disagreement clause on second surname | 1,090 | 0.9972 | 0.2416 |
| Match key: given-name initial-3 + both surnames + sex | 1,153 | 0.9801 | 0.2511 |
| Stepwise: strict, then N-1 + clause, then match key | 1,176 | 0.9813 | 0.2564 |

With about a thousand pairs per rule, recall here is uncertain by about 1.3 percentage
points in either direction (95% intervals), so the rules' recall figures are hard to tell
apart. The differences in precision between 0.93 and the others are clear.

Four things are worth drawing out of that table.

**The trade-off is real and visible.** Relaxing the strict rule to N-1 gains a
percentage point of recall and costs seven points of precision. There is no free
relaxation.

**The non-disagreement clause is the best value in deterministic linkage.**
Adding it to the N-1 rule rejected 107 pairs, of which 26 were genuine — three
wrong pairs removed for every right one lost. Precision recovers almost to the
strict rule's level while recall stays above it. It is worth considering for any
field that is often missing but reliable when present.

**Stepwise gives you graded output.** Measured precision was 1.000 in stage 1 (95%
interval 0.996–1.000), 0.889 in stage 2 (0.719–0.961) and 0.779 in stage 3
(0.681–0.854). No stage should be described as safe unconditionally. An analyst can be
told that stage 1 pairs have the strongest measured evidence, and may be suitable for
automatic acceptance if their error rate meets the quality the use case requires. The
weakest stage can be dropped for an analysis that needs high precision, without
re-running anything.

**Rules are not simply nested.** The strict rule is contained in both of the
others, as you would expect. But the N-1 rule with its clause and the match key are
not nested in each other: the match key found 90 pairs the N-1 rule missed, and
the N-1 rule found 27 the match key missed. They tolerate different errors. That is precisely
why running several rules and combining them is worth doing.

### Where deterministic rules stop

Every rule above shares one structure: a **binary** decision from an **exact**
comparison. Three consequences follow, and they are the reason the rest of this
chapter exists.

*Partial agreement is invisible.* A rule cannot express "these names are 80%
similar". Either the field agrees or it does not.

*Every agreement weighs the same.* Agreement on `GONZALEZ` — the most common
surname in both registers — counts exactly as much as agreement on a surname held
by three people in the country. The second is obviously far stronger evidence,
and no rule can say so.

*The dial is coarse.* You move along the precision/recall trade-off by adding or
removing whole rules, each of which has to be designed, tested and documented by
hand.

## Part 2 — The Fellegi–Sunter framework

Fellegi and Sunter's 1969 insight was that the evidential value of an agreement
on one field depends on two probabilities, and only on those two.[^1]

### The two questions

**The *m*-probability.** *Given that this pair really is the same person, how
often does this field agree?* This is about **data quality**. Accurately recorded
fields have a high *m*; fields full of typing errors and abbreviations have a
low one.

**The *u*-probability.** *Given that this pair is two different people, how often
does this field agree anyway, by coincidence?* This is about **discriminating
power**. Sex agrees by chance about half the time. A given name agrees by chance
almost never.

The ratio $m_j/u_j$ is what an agreement is worth. Taking a base-2 logarithm
turns the ratio into a **match weight** in bits, so that evidence from several
fields can be added rather than multiplied:

$$w_j = \log_2 \frac{m_j}{u_j} \text{ (agreement)} \qquad
w_j = \log_2 \frac{1-m_j}{1-u_j} \text{ (disagreement)} \qquad
w_j = 0 \text{ (not comparable)}$$

The total score for a pair is the sum of its field weights plus a term for the
prior odds that two randomly chosen records match. That total can be expressed on a
probability scale with $P = 2^W/(1+2^W)$, which is the number a linkage library
reports. It is a model estimate, and not automatically a calibrated probability:
[notebook 2.4.2](nb04-fellegi-sunter-by-hand.ipynb) explains the difference.

### What the model says about our data

Estimated directly on the bundled registers — *m* from the 4,500 known matches,
*u* from a random sample of 200,000 pairs:

| Field | *m* | *u* | Agreement weight | Disagreement weight |
|:--|--:|--:|--:|--:|
| Given name | 0.323 | 0.00015 | **+11.08** | −0.56 |
| First surname | 0.451 | 0.00147 | +8.26 | −0.86 |
| Second surname | 0.437 | 0.00178 | +7.94 | −0.83 |
| Sex | 0.916 | 0.50044 | +0.87 | **−2.58** |
| Nationality | 0.994 | 0.67053 | +0.57 | **−5.88** |

Read the columns separately before combining them.

**The *m* column is data quality, and here it is poor.** Among pairs we know are
the same person, the given name agrees exactly only 32% of the time and each
surname less than half the time.

But the averages hide the most important fact about this data. **Errors cluster by
record.** Count how many of the three name fields agree exactly in each true match:

| Name fields that agree exactly | True matches | Expected if errors were independent |
|:--|--:|--:|
| 0 | 1,994 | 1,139 |
| 1 | 1,164 | 2,002 |
| 2 | 259 | 1,146 |
| 3 | 1,083 | 212 |

Many pairs agree on nothing, about a quarter agree on everything, and few are in
between. That explains most of what this section finds. Exact matching stops near recall
0.24 because only a quarter of the matches agree on all three names. Better methods add a
few points because few matches *nearly* agree. And nothing recovers most of the rest,
because the fields available do not show that the two records belong together.

This is a property of this synthetic dataset. Draw the same table for your own data,
from a sample of confirmed matches, before assuming that the findings here apply.

**The *u* column is discriminating power**, spanning four orders of magnitude.

**The weights invert the intuition about which fields matter.** Agreement on a
given name is worth 11 bits — overwhelming evidence — while agreement on sex is
worth less than one. But look at the disagreement column: *disagreement* on
nationality is worth −5.88 bits and on sex −2.58, far stronger than disagreement
on a name. Genuine matches almost always agree on sex, so disagreement there is
real evidence against the pair; genuine matches disagree on names often enough
that it means comparatively little.

That asymmetry is the formal version of the non-disagreement clause invented by
hand in Part 1 — except that here its strength is measured rather than guessed.

### The honest result

The notebook first scores the 4,500 true matches and the 200,000 sampled
non-matches, scaling the sample up to the full 810 million pairs. On that
estimate, a threshold of 0 bits gives precision 1.0000 and recall 0.2676, which
would comfortably beat every deterministic rule.

It is wrong, and the way it is wrong is worth knowing. From 0 bits upwards none
of the sampled non-matches crosses the threshold, so the estimate reports zero
false matches. Scoring the full comparison exactly shows **237** false matches
among the 1,441 pairs proposed at 0 bits:

| Threshold | Pairs | False matches | Precision | Recall |
|:--|--:|--:|--:|--:|
| 0 bits | 1,441 | 237 | 0.8355 | 0.2676 |
| 3 bits | 1,133 | 8 | 0.9929 | 0.2500 |
| 5 bits | 1,083 | 0 | 1.0000 | 0.2407 |

Two hundred and thirty-seven false matches in 810 million pairs is a rate of
about three in ten million, and a random sample of 200,000 pairs would be
expected to contain fewer than one of them. **A precision estimated from a modest
random sample of non-matches cannot see a low false-match rate**, and at the
strict end of the threshold range a low false-match rate is the only kind there
is. On real data, without a ground truth to count against, this is why chapter
2.8 recommends a clerical sample stratified by score, over-sampling the uncertain
band, rather than drawing pairs at random.

Counted exactly, the comparison with the rules is clear. The best deterministic
rule, the stepwise design, gave precision 0.9813, recall 0.2564 and F1 0.4066.
The model's best F1 is 0.405. At comparable precision it reaches recall 0.2500,
and with no false links found, 0.2407.

**With exact comparison, the Fellegi–Sunter model did about as well as a
hand-written rule.** The difference is too small to mean anything. The comparison is
also not quite like for like, because the stepwise rule uses the first three letters of
the given name and the model only whole names. And all of these figures are in-sample:
the model and the threshold were built with the same 4,500 matches that score them.

That result deserves an explanation.

The framework has delivered real things: a continuous dial instead of five
discrete rules, weights derived from the data instead of judgement, a principled
treatment of disagreement, and an interpretable score. What it has *not* done is
move the ceiling. One reason is that it still compares values for **exact equality**.
To this model, `GONZALES` and `GONZALEZ` are as different as `GONZALES` and
`MARTINEZ`.

The scoring framework is necessary but not sufficient. What unlocks it is
comparing values that are *similar* rather than identical: string-similarity
measures with several levels of partial agreement, and phonetic encoding so that
names that sound alike compare alike. That is what
[chapter 2.6](implementing-in-splink.md) adds, and recall on this data does rise. It
rises modestly, for the second reason: as the table above shows, most missed matches are
not near-misses.

The principal lesson from this chapter is that probabilistic linkage is not a better
scoring rule bolted onto exact matching. Its power comes from being able
to use evidence that exact matching throws away.

### The assumption underneath

Adding field weights together is valid only if the fields are **conditionally
independent**: given that a pair is a match, agreement on one field should tell
you nothing about whether another agrees.

That assumption is essentially always false. In the bundled data, true matches
with both surnames recorded agree on *both* 1.55 times more often than independence would
predict.
The reason is intuitive: a record entered carefully tends to be right in every
field, and a record entered badly tends to be wrong in several. Errors cluster by
record, not by field.

The consequence is that the model **double-counts** correlated evidence and
tends to become overconfident: reported probabilities are more extreme than the truth
warrants. This is a known limitation of the framework, not a defect in your
implementation, and it has two practical implications:

- do not include several fields that are near-duplicates of one another;
- **evaluate the output empirically** rather than trusting the probabilities
  because the mathematics is correct ([chapter 2.8](evaluation.md)).

### One threshold or two

This toolkit uses a single threshold: pairs above it are links. Fellegi and Sunter's original
rule has **two**. Pairs above the upper one are links, pairs below the lower one are not, and
those in between go to clerical review. Where errors matter to individuals, use two.

## Choosing between them

Not an either/or in practice.

| | Deterministic | Probabilistic |
|:--|:--|:--|
| Use when | Identifiers are good, errors rare, explanation must be simple | Identifiers are imperfect and errors common |
| Effort | Low | Higher |
| Explaining it | "Here is the rule" | Requires explaining a model |
| Tuning | Add or relax whole rules | Move a threshold |
| Rare vs common values | Cannot distinguish | Can, with term-frequency adjustment |

Many operational linkage systems use a staged approach: a deterministic pass on records
with strong identifiers, followed by a probabilistic model for unresolved records. Even
where the final method is probabilistic, a deterministic rule remains a useful benchmark
for judging whether the additional complexity improves performance. If a probabilistic model cannot beat
a well-designed rule, that is worth knowing before you publish.

## Before any of this runs at scale

Both notebooks in this chapter quietly compared every pair, or sampled from them.
At 30,000 × 27,000 that is 810 million comparisons — feasible on a laptop. At
national scale it is not feasible at all.

[Chapter 2.5](blocking.md) is about making the comparison finite without
discarding the matches you were looking for.

[^1]: Fellegi, I. P. and Sunter, A. B. (1969). *A Theory for Record Linkage.*
Journal of the American Statistical Association, 64(328), 1183–1210.
