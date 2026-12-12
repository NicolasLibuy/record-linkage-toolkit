# 2.6 Implementing the model in Splink

Chapter 2.4 built a Fellegi–Sunter model by hand and found that it did about as well as a
hand-written deterministic rule. One reason is that every method so far asked only whether
two values were *identical*.

This chapter hands the work to [Splink](https://moj-analytical-services.github.io/splink/)
and removes that limit. Two notebooks accompany it:
[Building a Splink model](nb06-splink-settings-and-blocking.ipynb) and
[Estimating the model parameters](nb07-comparisons-and-training.ipynb).

```{note}
**This chapter works with names, not with hashed identifiers.** It is an alternative to the exchange in
[chapter 2.3](anonymisation.md), not the step after it. Chapters 2.6 to 2.9 assume the main case: one office
holds identifying data from both sources under a legal basis, and only its linkage team sees the names. The
analysts receive the linked file without them. If institutions cannot share names, use chapter 2.3, and accept
that only exact agreement can be found: similar names cannot be compared once they are hashed.
```

## Why a library

Three things make hand-rolled code impractical past this point.

**Scale.** Splink compiles its work to SQL and runs it in an analytical database
engine — DuckDB on a laptop, Spark or Athena on a cluster. The same model
definition runs at both sizes.

**Estimating *m* without labels.** Chapter 2.4 computed *m* from 4,500 known
matches. You will not have those. Splink estimates *m* by
expectation-maximisation, which is not something worth implementing yourself.

**Comparisons with levels.** This is the one that matters. A hand-rolled
comparison is binary. A Splink comparison has several ordered levels, and it
estimates a separate weight for each.

## The three ingredients

A Splink model is a `SettingsCreator` holding three things, plus a `Linker` that
binds them to data and a database backend.

```python
settings = SettingsCreator(
    link_type="link_only",
    blocking_rules_to_generate_predictions=blocking_rules,
    comparisons=comparisons,
    unique_id_column_name="unique_id",
    retain_intermediate_calculation_columns=True,
)

linker = Linker(
    input_table_or_tables=[left, right],
    settings=settings,
    db_api=DuckDBAPI(),
    input_table_aliases=["fonasa", "suseso"],
)
```

`link_type` is the decision from [chapter 2.1](defining-the-use-case.md):
`dedupe_only`, `link_only`, or `link_and_dedupe`.

`retain_intermediate_calculation_columns=True` keeps the per-level detail that
diagnostics need. Without it, `waterfall_chart()` fails later.

## Blocking rules

`block_on()` builds a rule from column names or SQL expressions, and a list of
rules is combined as a union — exactly the disjunctive design of
[chapter 2.5](blocking.md).

```python
blocking_rules = [
    block_on("nombre_clean", "ap1_clean"),
    block_on("ap1_clean", "ap2_clean"),
    block_on("ap1_dm", "ap2_dm"),
    block_on("nombre_dm", "ap1_dm"),
]
```

Each becomes a readable SQL join condition, which is one reason blocking
decisions are easy to document.

**Count before committing.** `count_comparisons_from_blocking_rule()` tells you
how many pairs a rule generates before you run anything, and
`cumulative_comparisons_to_be_scored_from_blocking_rules_data()` shows how the
union accumulates rule by rule.

In general, a rule that adds no pairs after the others can be dropped. Check the logic
before you count: a rule that is another rule plus one more condition can never add
anything.

The order also matters. Here the two exact rules are contained in the two phonetic ones.
They are kept, and placed first, because Splink records in `match_key` the first rule that
found each pair, which tells you later which pairs agreed exactly. The four rules together
give the candidate set of **8,855 pairs** used from here on.

## Comparisons

A comparison tells Splink how to compare one field. The library provides
ready-made ones, and the shift from chapter 2.4 is visible immediately in what
`NameComparison` generates:

| Level | Condition |
|:--|:--|
| null | either value missing |
| exact | values identical |
| Jaro-Winkler ≥ 0.92 | very similar |
| Jaro-Winkler ≥ 0.88 | similar |
| Jaro-Winkler ≥ 0.70 | loosely similar |
| else | everything else |

Six ordered levels instead of two, each with its own estimated *m*, *u* and
weight. `GONZALES` and `GONZALEZ` no longer sit in the same bucket as `GONZALES`
and `MARTINEZ`.

The three similarity thresholds are Splink's defaults and have not been tuned for this
data. Jaro-Winkler gives extra credit for a shared beginning, which may not suit every
naming system.

### Phonetic encoding

Passing a Double Metaphone column adds a level for names that *sound* alike
without being spelt alike — the idea used for blocking in chapter 2.5, now used
for scoring. Splink places it between the 0.88 and 0.70 similarity levels. It catches
names that sound alike but whose spelling is not close enough for the stricter levels.

```{note}
Double Metaphone returns **two** codes per name, a primary and an alternate.
Blocking needs one comparable value, so store the primary code as a string.
Splink's `dmeta_col_name` argument, by contrast, expects **both** codes as a
list. Passing the string form produces an opaque database error
(`No function matches ... list_distinct(VARCHAR)`) rather than a helpful message,
so keep two columns.
```

### Term-frequency adjustments

Chapter 2.4 identified a defect it could not fix: agreement on `GONZALEZ` — the
most common surname in both registers — counted exactly as much as agreement on a
rare surname.

`.configure(term_frequency_adjustments=True)` fixes it. Splink counts how often
each value occurs and scales the weight for that specific value, so agreeing on a
rare name is worth more than agreeing on a common one. Use it on any
field where some values are much more common than others.

## Estimating the parameters

Three parameters, three different methods, because they are three different kinds
of quantity.

| Parameter | Estimated by | Function |
|:--|:--|:--|
| **λ** | A deterministic rule plus an assumed recall | `estimate_probability_two_random_records_match()` |
| ***u*** | Sampling random pairs, nearly all non-matches | `estimate_u_using_random_sampling()` |
| ***m*** | Expectation-maximisation | `estimate_parameters_using_expectation_maximisation()` |

**λ** rests on an assumption you supply: what share of true matches your strict
rule finds. On this data we passed `recall=0.5`, which chapter 2.4 shows is
optimistic — the strict rules found about a quarter. Justify this number from a
clerical sample where you can, and test how much the result moves if it is wrong. Here it
moves a little: assuming 0.25 gives 1,302 links at the 0.9 threshold, and assuming 1.0
gives 1,238, against 1,267 with 0.5.

***u*** must be estimated from *randomly drawn* pairs, not from the candidate
pairs. Blocking makes the candidate set unrepresentative by design — a fact
visible in the notebook, where the first surname has no pairs at all in its
lowest comparison levels, because almost every blocking rule requires it to
agree.

***m*** needs EM, because it asks about matches and we have no labelled matches.
EM runs on a subset of pairs blocked on some field; the field used for that
blocking cannot have its own *m* estimated in that session, so you run several
sessions with different training rules and let them cover each other.

**Always set a seed.** `estimate_u_using_random_sampling()` draws a random sample, and it
accepts a `seed` argument. Without one, two runs give slightly different parameters and
scores. With one, the results repeat:

```python
linker.training.estimate_u_using_random_sampling(max_pairs=5e6, seed=1)
```

The seed makes a result repeatable, not more accurate. [Chapter 2.9](end-to-end-example.md)
shows how little the choice of seed matters here. Seeded runs agree to many decimal places
but not to the last digit, so compare rounded figures.

**Read the training log.** Splink stops EM after 25 iterations by default, whether or not
the parameters have settled. Compare the last change it prints with the tolerance. In this
model one of the three sessions stops at that limit, with a change only just above the
tolerance.

## Look for parameters close to zero

Training can push an *m* value to almost exactly zero, when no likely match in the training
pairs fell on that level. In this model the *m* for a disagreement on nationality came out
near 10⁻¹⁹. Taken literally, that says a true match can **never** disagree on nationality, so
one miscoded field would rule a pair out whatever the names say. Measured on the known
matches, about one in 180 disagrees.

The notebook repairs this with a visible **floor**: no level may have an *m* below 0.001,
and each field is then rescaled so that its values add up to one. The choice of 0.001 is a
judgement, so it belongs in the documentation. In this data the floor does not change which
pairs are accepted at 0.9. It matters for the next dataset.

## What the estimates look like, and a warning about reading them

Because chapter 2.4 measured *m* and *u* directly from the known matches, we can
check what EM produced without them.

| Field | *m* by EM | *m*, all true matches | *m*, true matches on the training rule | *u* by sampling | *u* calculated |
|:--|--:|--:|--:|--:|--:|
| Given name | 0.916 | 0.323 | 0.894 | 0.000156 | 0.000148 |
| First surname | 0.956 | 0.451 | 0.908 | 0.001584 | 0.001555 |
| Second surname | 0.940 | 0.437 | 0.970 | 0.001759 | 0.001627 |
| Sex | 0.999 | 0.916 | 0.996 | 0.500790 | 0.500475 |
| Nationality | 0.999 | 0.994 | 1.000 | 0.670000 | 0.670265 |

**The *u* estimates are close**, within about 8% of the calculated values. Random sampling
answers "how often do two different people agree on this?" directly.

**The *m* estimates for names are far from the values among all true matches.** EM puts
exact agreement on the given name at 0.92, where the measured value is 0.32.

This is not a bug, and it will happen to you. Each training session sees only the pairs
that satisfy its own rule, for example pairs that agree exactly on both surnames. So it
estimates how often the given name agrees *among matches whose surnames already agree*. The
third column of *m* measures exactly that, and it is close to what EM found. If the fields
were independent the rule would make no difference. But errors cluster by record, as
[chapter 2.4](linkage-approaches.md) showed, so a record with clean surnames nearly always
has a clean given name too.

λ is too low for a different reason. It implies about 2,400 matches where there are 4,500,
because we assumed that the strict rules find half of all matches when they find about a
quarter.

Two consequences:

- **Do not quote Splink's estimated parameters as facts about your register.** "Our
  register's given-name accuracy is 92%" would be wrong.
- **Judge the model by how it ranks pairs, not by whether its parameters look
  plausible.** A model with biased parameters can still separate matches from non-matches
  well. Whether it does is an empirical question, for [chapter 2.8](evaluation.md).

## Did it work?

The point of this chapter was to move recall. Against everything that came
before:

| Method | Precision | Recall |
|:--|--:|--:|
| Exact match on hashed identifiers (2.3) | 1.0000 | 0.2400 |
| Best deterministic rule (2.4) | 0.9813 | 0.2564 |
| Fellegi–Sunter, exact comparison, by hand (2.4), best F1 | 0.8355 | 0.2676 |
| Fellegi–Sunter, exact comparison, by hand (2.4), perfect precision | 1.0000 | 0.2407 |
| **Splink model, threshold 0.95** | **1.0000** | **0.2747** |
| **Splink model, threshold 0.50** | **0.9842** | **0.3049** |

Be precise about what that shows. The thresholds in this table were picked by looking at
the same labels that score them, so all the figures are in-sample. At the same observed
precision of 1.0000, fuzzy comparison buys about 3.4 percentage points of recall over the
hand-built exact model (0.2407 to 0.2747). At a precision around 0.98 to 0.99, it buys about
5.5 points (0.2500 for the exact model at 0.9929, against 0.3049 at 0.9842). Both are
real gains on pairs no exact method could see. Neither is a transformation.

The honest summary of chapters 2.3 to 2.6 is that **method improvements moved
recall from 0.24 to 0.30 on this data, and the remaining constraint is not the
model.**

What is it, then? Blocking looks like the obvious answer. Only 41.8% of true matches ever
become candidate pairs, and at 0.9 the model finds 67% of those. So the notebook tests it, by
scoring every pair that agrees on *any one* name:

| Pairs scored | Reachable matches | Accepted at 0.9 | Correct | Recall |
|--:|--:|--:|--:|--:|
| 8,855 (four rules) | 1,881 | 1,267 | 1,262 | 0.280 |
| 2,419,524 (any one name as well) | 2,683 | 1,334 | 1,329 | 0.295 |

Hundreds of times more pairs, and recall barely moves. **The limit is the identifying
information.** Many true matches agree on no name at all, and sex and nationality cannot make
up for it. Another identifier, above all a date of birth, would help far more than further
work on blocking rules or on the model.

Your data may be different. The point is to run the test before deciding where to spend the
effort.

## Saving the model

A trained model is a JSON file of settings and estimated parameters — small,
readable, and reviewable.

```python
linker.misc.save_model_to_json("models/linkage-model.json", overwrite=True)
```

Load it later by passing the path where settings would go:

```python
linker = Linker(tables, settings="models/linkage-model.json", db_api=DuckDBAPI())
```

Estimation is slow and scoring is fast, so train once and load thereafter. A saved model
also lets someone else audit the linkage, or apply it to new data, without repeating the
estimation. This toolkit ships its trained model, and the following chapters load it.

[Chapter 2.7](thresholds-and-clustering.md) takes that file and turns scores into
a linked dataset.
