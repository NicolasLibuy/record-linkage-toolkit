# 1.1 The demand for linked data

Statistical offices are increasingly asked questions that no single source can
answer.

How many children who spent time in social care go on to complete secondary
school? Are the households receiving a housing subsidy the ones the programme
was designed for? How many people who entered the country last year are still
here, and are they working? Do the deaths recorded by the civil registry match
the deaths recorded by the health system, and if not, which is incomplete?

Each of these questions is about the same person appearing in two places. The
information exists — it is simply held in two systems, built by two
institutions, for two purposes, with no shared identifier between them. Record
linkage is how a statistical office recovers the connection.

## What linkage is used for

There are four distinct reasons an office links data, and they call for
different amounts of care.

**To combine information that is not recorded in one place.** The most common
case. One source holds the exposure and another holds the outcome; neither
holds both. Linking them creates a dataset that answers a question neither
source could.

**To assess and improve data quality.** Two sources that cover the same
population are a check on each other. If a civil register records 40% fewer
deaths than the health system, linking them tells you where the gap is, and
which records are missing from which system. Linkage used this way produces a
coverage estimate, not a new dataset.

**To enrich an existing dataset.** A survey with 4,000 respondents and rich
detail can be linked to an administrative register to add variables that would
have been expensive or unreliable to ask about, or to follow respondents over
time without re-contacting them.

**To answer new questions without new collection.** Often the most
economically significant reason. A linked dataset built once can support many analyses that
would each otherwise have required a survey.

## Why this matters for the 2030 Agenda and beyond

The commitment to leave no one behind is, statistically, a commitment to
disaggregation. Indicators must be reported not only nationally but by sex, age,
income, disability status, migratory status and geography, and reported often
enough to act on.

That is difficult to satisfy from surveys alone. A national sample designed to
produce a reliable national estimate is usually too small to produce reliable
estimates for a small subgroup in a small area, and running it more often than
annually is rarely affordable. Administrative sources have the opposite profile:
they cover the whole population and are updated continuously, but each covers
only its own domain, and none was designed to measure an SDG indicator.

Linkage is what lets an office use the coverage and frequency of administrative
sources while retaining the definitional precision of a statistical one. It is
one of the methods the United Nations Statistics Division supports under the
[Data for Now](https://unstats.un.org/capacity-development/data-for-now) initiative for
exactly this reason: it makes better, more timely, more disaggregated statistics
possible from data that a country already holds.

It is also, in most offices, cheaper than the alternative. The marginal cost of
answering a new question from linked administrative data is analytical time. The
marginal cost of answering it from a new survey is a survey.

## Systems that already do this

None of this is experimental. Offices and agencies have been running linked-data systems for
years, at national scale. England links health, education and social care records for children.
New Zealand maintains a research database that joins data from across government. Chile uses a
linked register of households to decide who is eligible for social programmes.
[Chapter 5.2](../05_practices/other-practices.md) describes these and other country examples.

They differ in purpose, but they share a structure. Each takes records that institutions generated
for their own operational reasons and connects them at the level of the individual person or
household. And each had to solve, first, the problem this toolkit is about: deciding which record
in one system refers to the same person as a record in another.

Where a country has a reliable universal identifier, that problem is small. Where
it does not, it is the whole job. The
[next chapter](limits-of-single-source.md) looks at why the sources you already
hold cannot answer these questions on their own, and what changes when you have
a usable identifier and when you do not.
