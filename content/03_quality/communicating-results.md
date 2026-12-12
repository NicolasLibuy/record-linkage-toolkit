# 3.2 Communicating results

Four diagnostic charts come out of a linkage model, and none of them belongs in a
statistical bulletin. They are instruments for the team that built the linkage.
A general audience needs two charts, and they are different charts.

The accompanying notebook,
[Charts and exports](nb11-charts-and-exports.ipynb), produces all of them.

## The four diagnostics

### Match weights — what the model believes

The model in one picture: every comparison level, and what agreement or
disagreement at that level is worth in bits.

**Use it to** sanity-check the model before trusting its output, and to explain
to a technical reviewer what the model does.

**Look for:**

- *A level sitting at zero or a suspiciously round value.* It was probably never
  trained and is at a default. Splink warns about this during training; the chart
  is where you notice you ignored the warning.
- *Non-monotonic levels* — a looser similarity level worth more than a stricter
  one. A warning sign, usually meaning too few pairs reached that level for a
  stable estimate. This toolkit's model has one: for the given name, a phonetic match is
  worth more than a Jaro-Winkler similarity above 0.88. Both are strongly positive, so the
  effect is small, but say so when it happens.
- *An enormous negative weight.* The model is treating a disagreement as impossible. Before it
  was repaired, this model gave a disagreement on nationality about −61 bits (chapter 2.6).
- *One field dominating.* Check it is not a near-duplicate of another field, which
  would double-count the same evidence — the independence problem from chapter
  2.4.

**When it misleads.** The *m* values were estimated on pairs that already agree on other fields. A
tall bar means "strong evidence in this model", **not** "this field is accurate in our register". Chapter 2.6
shows how far apart those two can be: EM estimated an exact-match *m* of 0.92 where the measured value was 0.32.

### m and u separately

The same parameters split into their components. More useful than it sounds,
because *m* and *u* answer different questions and fail in different ways.

**Use it to** diagnose *which* of the two estimates is the problem when a weight
looks wrong.

The *u* panel should reflect your data's frequency structure: common values agree
often by chance, rare ones almost never. The *m* panel should reflect your data
quality. A *u* that contradicts what you know about cardinality means the sampling
went wrong. An *m* near 1.0 for exact agreement means that almost every pair in the training set agreed on
that field. That is the case here, because the training rules select pairs whose other fields agree.

### The score distribution

The single most informative chart about whether the linkage worked at all.

**Use it to** decide whether the model separates the two populations, and where a
threshold can sensibly sit.

You want two humps with a thin region between them. A threshold in the thin
region decides few pairs, so the decision is cheap. A **single smooth
distribution** is the warning sign: the model cannot separate matches from
non-matches, and no threshold will fix it. The answer then is better comparisons
or better blocking, not a better cut-off.

**When it misleads.** This chart shows only *candidate* pairs. Matches discarded
by blocking appear nowhere in it. A beautifully bimodal histogram is entirely
compatible with having lost 60% of the true matches upstream — as, on this
toolkit's data, it is.

### The waterfall — one decision at a time

The other three charts are about the model. This one is about a single pair: how
each field moved its score from the prior to where it landed.

**Use it for** clerical review, and for answering "why did this pair score that?"
— including when the person asking is an auditor or a data subject.

This is the chart that makes a linkage explainable. "The model gave 0.62" is not
an explanation. "The surnames agreed strongly, the given name only loosely, and
sex disagreed" is.

## The two charts for everyone else

### 1. Did the linkage work equally well for everyone?

A bar chart by some characteristic, with the overall rate as a reference line.

Which rate depends on what you know. **Recall**, the share of true matches found, needs an answer key or a
clerical estimate. On your own data you will usually plot the **linkage rate**, the share of records that
were linked, and you should label it as such. The two are not the same:
[chapter 2.8](../02_producing/evaluation.md) sets them side by side.

On this toolkit's data recall is uneven. At a threshold of 0.90, 12% of true matches are found for given
names of six characters or fewer and 40% for names of sixteen or more, around an overall rate of 28%. Where
no given name was recorded, 3% are found. Give that last group its own bar: leaving it out hides the people
the linkage serves worst. And if you know what is behind a pattern, say it. Here the short names are mostly
truncated versions of longer ones.

That chart is a claim about **fitness for purpose**, and it is the one an informed
reader wants. If your analysis compares groups whose results differ that
much, part of the difference between them is an artefact of the linkage, and the
publication has to say so.

Publishing it is uncomfortable and it is the right thing to do. A reader who
discovers differential linkage error for themselves, after using your data, will
trust nothing else in the publication.

### 2. How certain are the links we published?

A distribution of confidence among the *accepted* links — not the raw score
distribution, which includes everything you rejected.

It lets a reader judge how much of the result rests on marginal decisions. On
this data, 1,187 of 1,267 published links score above 0.99 and only 31 are between
0.90 and 0.95. That is worth a reader knowing, and it costs one chart. Label the axis as a model
estimate: a score of 0.99 is not a verified 99% chance.

## Design notes

A few things that make these charts work, in any tool.

**One series needs no legend.** The title names what is plotted. Legends are for
distinguishing series, and a legend box with one entry is clutter.

**Label the bars directly.** A reader should not have to trace a bar back to an
axis to read a number that matters.

**Give a reference line for the overall rate.** Levels and spreads are different
claims, and a reference line lets one chart carry both.

**Never use colour alone to carry meaning.** Roughly one man in twelve has a
colour-vision deficiency. Where two series must be distinguished, check the pair
is separable under simulated deuteranopia and protanopia, and give each series a
direct label as well.

**Recessive grid, prominent data.** Grid lines at a very light grey, top and
right spines removed, and the data in full colour.

## Dashboards

Splink exports self-contained HTML dashboards. The **comparison viewer** shows
the score distribution, lets a reviewer filter to any region of it, and displays
the field-by-field comparison for individual pairs.

```{warning}
A dashboard is a single HTML file with the **names and other values of the records embedded in it**. On
real data it is a file of personal data. Do not email it or put it on a shared drive. Reviewers should open
it inside the secure environment where the registers are kept, and it should be deleted when the review is
finished.
```

These are working tools, not publication outputs. They are the fastest way for someone who did not build the model to
develop a feel for what it does — and the fastest way to spot a systematic error,
because patterns in the borderline region become obvious when you can page
through them.

## The deliverable

Six artefacts. Anything less and someone will have to guess.

| Artefact | Who needs it |
|:--|:--|
| Linked pairs (crosswalk) | The analyst joining the data back |
| Cluster assignment | Anyone counting people rather than pairs |
| Trained model (JSON) | Anyone re-running or auditing the linkage |
| Preparation and pipeline code, version-controlled | Anyone reproducing it |
| Quality statement | Anyone using or citing the output |
| Diagnostic charts | Reviewers and auditors |

Two of those are easy to omit and expensive to omit.

**The trained model is part of the deliverable.** Without it the linkage cannot easily be audited, or
applied to new data in the same way. Record the seed and the library versions with it.

**The crosswalk is personal data, even without names.** It maps record identifiers from one register to the
other, so it reveals who appears in both. Control access to it as you would for the registers themselves, and
move it between institutions only under an agreement that covers it.
