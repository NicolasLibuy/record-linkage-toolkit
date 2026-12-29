# 5.3 Submit your country case

If you would like your country's example to be included in
[section 5.2](other-practices.md), please submit it to UNSD with the online form:

**[Submit your country case](https://forms.cloud.microsoft/pages/responsepage.aspx?id=2zWeD09UYE-9zF6kFubccETXM9iCOa9Pq2cittck2NhUNTdZRzNSTVFHNVVPVzgzQVBXUE9SUVpRNi4u&route=shorturl&b2b=true)**

```{note}
If the form asks you to sign in and you cannot, please
[open an issue](https://github.com/NicolasLibuy/record-linkage-toolkit/issues) and UNSD will get in touch.
```

## What qualifies

**One criterion: the linkage is in production or in use for official
statistics.**

A well-argued project proposal is not a country practice. Neither is a pilot that
produced a result nobody uses, nor a methodological study, however good. The
distinction matters because the purpose of this section is to show other offices
what *worked in an operating statistical system* — including the parts that are
never in a methods paper: how access was obtained, who runs it, what broke.

Concretely, a case qualifies when:

- the linkage has been run on real national data, not only on a sample or a
  synthetic extract;
- its output is used — in a published statistic, an operational register, or a
  decision process;
- the office is willing to have it described publicly.

A case does **not** qualify merely because the linkage worked. It has to be in
use.

## Why the bar is set there

**A proposal teaches a different lesson.** A well-designed linkage that never ran tells a reader what a good design looks
like, and nothing about what happens when it meets a real register, a real legal department and a real deadline. That second
thing is what is scarce.

**Publishing a case implies an endorsement.** An office reading this section will reasonably assume that a listed case is one
to copy.

Cases are added as each is ready. There is no deadline.

## Who can contribute?

Any national statistical office, or any national institution producing official statistics, is welcome to contribute a case
meeting the criterion above, whether or not it has any connection to the training programme behind this toolkit, and whether
or not it used the methods described here.

A case that reached production with RELAIS, with fastLink, with a deterministic
rule set, or with software written in-house is as welcome as one that used
Splink. What is being documented is the *practice*, not the tool.

## How to contribute a case

Send your case to UNSD with the [online form](https://forms.cloud.microsoft/pages/responsepage.aspx?id=2zWeD09UYE-9zF6kFubccETXM9iCOa9Pq2cittck2NhUNTdZRzNSTVFHNVVPVzgzQVBXUE9SUVpRNi4u&route=shorturl&b2b=true). A case write-up is short, one to two pages, and should
cover the following. Nothing here requires disclosing anything confidential; if a question
cannot be answered publicly, say so, which is itself informative.

### 1. The use case
What was linked to what, and what statistic or process it feeds. What the office
could not do before.

### 2. Institutional setting
Which institutions were involved and what the legal basis was. How access was
obtained, and roughly how long that took. **This is the part other offices most
want and most rarely get.**

### 3. Data
The sources, their approximate size and coverage, the identifying variables
available, and whether a common identifier existed.

### 4. Method
Deterministic, probabilistic, or both, and in what order. The software. Blocking
strategy. How parameters were estimated. How the threshold was chosen and by
whom.

### 5. Quality
What was measured and how — precision, recall, the basis for estimating them, the
blocking ceiling if known. Whether error was found to be differential, and across
what. What could not be measured.

### 6. Production
Who owns and runs the pipeline. How often it runs. What happens when a source
system changes.

### 7. What you would do differently
The most useful section of any case study, and the one most often omitted.

### 8. References
Links to any published methodology, so a reader can go to the primary source.
