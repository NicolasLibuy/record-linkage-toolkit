# 2.3 Pseudonymisation and safe data preparation

Linkage needs identifying information. Data protection exists to limit who sees
identifying information. This chapter is about the standard way of balancing these
two requirements, what it achieves, and, the part usually left out, how many true
matches it can cost.

The accompanying notebook,
[Building pseudonymous identifiers](nb02-pseudonymisation.ipynb), implements
the methods described in this chapter and measures their impact on the matches found
in the bundled data.

## Anonymisation and pseudonymisation are not the same

The words are used loosely, and the distinction usually matters legally. The details
depend on your law, so check the definitions that apply to you.

**Anonymisation** removes the possibility of identifying an individual. Under many
data protection laws, data that is truly anonymous is no longer personal data. It is also, by construction, no longer linkable at the
individual level, because linkage *is* identification of a sort.

**Pseudonymisation** replaces direct identifiers with a substitute value. The
data remains personal data: with the right additional information, individuals
can still be singled out. It reduces risk; it does not remove it.

Every technique in this chapter is pseudonymisation. If someone tells you a
hashed name field is "anonymised", they are mistaken, and the mistake has
consequences for how the file must be handled.

## The threat model

Be specific about what you are protecting against. Three distinct risks:

- **Accidental disclosure.** A file with names in it is emailed, lost, or copied
  to the wrong place. Pseudonymisation helps a great deal.
- **The recipient looking at things they should not.** An analyst who only needs
  outcomes should not receive names. Pseudonymisation, combined with the
  separation principle below, addresses this directly.
- **A determined attacker with side knowledge.** Someone who knows a person is
  probably in the file and wants to confirm it, or who holds a public list of
  names to test against. Pseudonymisation helps only if it is done correctly, and
  a naive implementation helps not at all.

The third is the one that determines the design.

## The separation principle

A widely used institutional pattern for protecting privacy in linkage:

- the people who perform the **linkage** see identifiers but not the substantive
  content — no incomes, no diagnoses, no outcomes;
- the people who perform the **analysis** see the content but not the
  identifiers — they receive a linked file keyed on a pseudonym.

Sometimes a trusted third party performs the linkage precisely so that neither
data controller ever sees the other's identifiers.

In practice this means producing **two files from each source**, with different
audiences:

| File | Contains | Who holds it |
|:--|:--|:--|
| **Shareable extract** | Pseudonymous key plus only the attributes the analysis needs | Can cross an institutional boundary, under an agreement |
| **Internal linkage key** | The mapping from pseudonym back to the record and its identifiers | Never leaves the institution that made it |

Keep the attributes in the shareable extract to a minimum. Sex or nationality does not
name anyone, but every extra attribute makes it easier to work out who a row is about.

The internal key is what lets you attach results back to your own records once
the linkage returns. Losing it means the linked output cannot be used.

## Hashing, and how to do it properly

A cryptographic hash function turns any input into a fixed-length string. It is
deterministic — the same input always yields the same output — and it cannot
practically be run backwards. Two institutions can therefore hash the same
person's details independently and get the same value, without either sending
the other a name.

Two properties matter here, and they pull in opposite directions.

**The avalanche effect.** Changing one character changes the entire output.
Good for security. Fatal for tolerance: two records for the same person that
differ by a single typographical error produce two unrelated hashes. There is no
such thing as an approximate hash match.

**Determinism.** The same input always gives the same output — which means that
if the space of possible inputs is small, an attacker simply hashes all of them.
Hashing the value `M` or `F` yields two hashes that anyone can reproduce in a
second. Hashing a name is not much harder: national name frequency lists are
public, so an attacker with a candidate list can hash every entry and compare.
This is a dictionary attack, and it works.

### Use a secret key: HMAC

The defence is to mix a secret into the calculation, so that an attacker without the
secret cannot precompute anything. The standard construction is called **HMAC**. Every
common language has an implementation, and you should use it rather than joining a
secret to the value yourself.

Both institutions must use the **same** key, or their identifiers will never agree. (A
shared secret of this kind is sometimes called a *pepper*. A *salt*, which is different
for every record, is right for stored passwords and useless for linkage.)

The key is the whole security of the scheme, so:

- it is **never** in code, in a notebook, or in version control. Read it from an
  environment variable or a secrets vault;
- it is shared through a channel separate from the data;
- it is different for each project, so that files from two projects cannot be linked to
  each other;
- if it leaks, every identifier produced with it is compromised and must be re-issued.

### What a secret key does not protect against

**Insiders.** The key stops outsiders. Anyone who holds it, at either institution, can
hash a list of names and test which of them are in the other file. Where that matters,
use a trusted third party, or let a separate custodian hold the key, so that nobody
holds both the key and the other side's file.

**Frequency.** Equal inputs give equal outputs. If a file has several rows per person,
anyone can see how often each identifier repeats, even without the key. Hashing fields
one by one is worse: the most common hashed surname is very probably the most common
surname in the country.

### The key string

What you hash matters as much as how. The input is a **canonical key string**:
cleaned identifying fields, in a fixed order, with a fixed separator. Two
decisions have to be taken explicitly, and both change your results:

- **Which fields are required.** A record missing a required field gets no
  identifier and cannot be linked at all.
- **How a missing optional field is represented.** An empty string is not the
  same as an absent field, and both institutions must make the identical choice
  — otherwise their hashes will never agree.

The second decision is quietly consequential. Treating a missing second surname
as an empty string keeps the record linkable, but a person whose second surname
is recorded in one system and not the other will produce two different
identifiers. They are the same person, and the method will not find them.

Write all of this down in one shared specification: the algorithm, the text encoding,
the cleaning code and its version, the fields and their order, and how missing values
are handled. Include a **test vector**, which is a made-up person and the identifier it
must produce. Each side checks it before exchanging any data. The notebook produces an
example.

## What it costs: the numbers

This is the part that is usually asserted rather than measured. The bundled data
is synthetic, so we know that exactly 4,500 people appear in both registers, and
we can score the method.

Requiring given name, first surname, sex and nationality (second surname included
when present):

| | Result |
|:--|--:|
| Records that received an identifier (health register) | 25,278 of 30,000 (84.3%) |
| Records that received an identifier (social security) | 23,415 of 27,000 (86.7%) |
| Pairs proposed | 1,080 |
| Pairs that were correct | 1,080 |
| **Precision** (95% interval) | **1.000** (0.996–1.000) |
| **Recall** (95% interval) | **0.240** (0.228–0.253) |
| True matches never found | 3,420 |

Read those two numbers together.

**No false link was found.** Five cleaned identifying fields agreeing exactly is
strong evidence. But zero errors among about a thousand pairs is still compatible with
a true error rate of up to about 0.4%, and the risk grows with the size of the files. In
registers of tens of millions, some different people will share all five values.

**Recall is 0.240.** Three quarters of the real matches were never found, for two
structural reasons:

1. In 1,149 of them, at least one of the two records never received an identifier,
   because a required field was missing. (About 15% of all records are in that
   position.)
2. In the other 2,271, the two identifiers differ. Any difference in any field — one letter, one accent that survived cleaning,
   an abbreviated given name, a second surname present in one system only —
   produces two unrelated hashes.

No amount of care in the hashing improves this. The method cannot tolerate
error, and administrative data contains error. That is a ceiling, not a bug.

## Two things to take from this

**First, a privacy mechanism has excluded a subpopulation.** The 15% of records
with a missing required field were removed from the analysis by a decision that
looked purely technical. Whether those records differ systematically from the rest
is now a question that must be examined empirically. In many administrative systems,
missing identifying information is associated with particular collection processes or
population groups, but the direction and size of that association should not be
assumed. This is where differential linkage error enters a project,
long before anyone computes a match weight.

**Second, exact matching on pseudonyms is a floor, not a ceiling.** It is an
excellent first pass: fast, defensible, and with very few false links in files of this
size. Many offices run it as stage one and apply something more
tolerant to what remains. What it cannot do is deliver a complete linkage, and
publishing a match rate from it without saying so would understate the overlap
between two registers by a factor of about four.

## When you cannot exchange identifiers at all

Some settings forbid sharing even pseudonymised identifying data. Two
approaches exist beyond the scope of this toolkit, both worth knowing by name:

- **Privacy-preserving record linkage (PPRL)** encodes identifiers into
  structures — commonly Bloom filters — that permit *approximate* comparison
  without revealing the underlying values, recovering some of the tolerance that
  plain hashing destroys, at the cost of a more complex protocol and some
  residual attack surface.
- **Trusted third-party models**, where a designated body receives identifiers
  from both sides, performs the linkage, and returns only linked pseudonyms.

PPRL is described further under Reference Materials, and the trusted third party
in chapter 1.3. This toolkit assumes the common case: an office that can hold identifying data
from its sources under an appropriate legal basis, and wants to link it well.

[Chapter 2.4](linkage-approaches.md) takes up the problem this chapter exposed —
how to compare records that nearly agree, instead of demanding that they agree
exactly.
