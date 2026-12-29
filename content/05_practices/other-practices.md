# 5.2 Country practices and examples

The following cases are each drawn from published documentation by the institutions responsible, not from
secondary description. They are here because each settles a question this toolkit raises, using evidence from
real systems rather than from a worked example.

The domains are the ones described in [chapter 5.1](linkage-by-use-case-domain.md). Some cases belong to more than one.

| | Country | Domain | Main method described |
|:--|:--|:--|:--|
| 5.2.1 | United Kingdom | Population and household registers | Deterministic, then probabilistic, then clerical |
| 5.2.2 | Uruguay | Population and household registers | Deterministic, then probabilistic |
| 5.2.3 | Colombia | Population and household registers | Deterministic |
| 5.2.4 | Chile | Social protection | Deterministic, on a national identifier |
| 5.2.5 | Australia | Population and household registers; Social protection | Probabilistic, with Splink; deterministic before |
| 5.2.6 | England | Health; Education and labour; Social protection | See the source |
| 5.2.7 | New Zealand | Several domains | See the source |

The last two are research data infrastructure rather than the production of official statistics. They are included
because they show what permanent linked-data systems look like.

If your office has a case to add, see [Submit your country case](country-case-examples.md).

## 5.2.1 United Kingdom: population and household registers

*Matching the 2021 Census to the Census Coverage Survey.*

**Source.** Office for National Statistics,
[*Quality Control and Quality Assurance Strategy for 2021 Census to CCS Person and
Household Matching*](https://uksa.statisticsauthority.gov.uk/wp-content/uploads/2021/11/EAP163-Quality-Control-and-Quality-Assurance-Strategy-for-2021-Census-to-CCS-Person-and-Household-Matching.pdf)
(Shipsey and Edwards, May 2021), paper EAP163, published by the UK Statistics
Authority.

Matching the Census Coverage Survey to the census is part of producing the
population estimate, and the office notes that the estimation process "does not
deal well with errors in matching". So it sets targets in advance:

> - Fewer than 0.1% false positives (incorrect matches) i.e. precision is greater
>   than 99.9%
> - Fewer than 0.25% false negatives (missed matches) i.e. recall is greater than
>   99.75%

The paper then does something worth copying: it translates those percentages into
counts. In 2011 they meant fewer than 650 incorrect matches and fewer than 1,629
missed ones. A percentage is hard to argue about; a count of wrong records is not.

**What settles a question here.** The 2021 matching runs in six sequential
stages:

1. automatic deterministic matchkeys
2. automatic probabilistic matching, above a threshold
3. clerical review of the probabilistic **clerical resolution zone**
4. clerical review of matched households containing unmatched persons
5. clerical review of unmatched households containing matched persons
6. clerical review of automatically generated lists of best possible matches

That is the stepwise design of
[chapter 2.4](../02_producing/linkage-approaches.md) in production, at national
scale, on a statistic that matters — deterministic first, probabilistic on the
residue, and clerical review of the uncertain middle rather than a threshold
deciding it silently.

It also confirms the argument in
[chapter 2.7](../02_producing/thresholds-and-clustering.md) that the borderline
band deserves human judgement. ONS does not set a threshold and accept the
consequences; it defines a resolution *zone* and staffs it.

Note finally that precision is estimated by **sampling** the matches produced by
each method, with an estimated global false-positive rate assembled from the
parts. Even here, with a census, there is no full ground truth — the office
estimates precision the way [chapter 2.8](../02_producing/evaluation.md)
describes.

## 5.2.2 Uruguay: population and household registers

*The Combined Census of 2023.*

**Source.** Instituto Nacional de Estadística (Uruguay),
[*Metodología del Censo Combinado 2023*](https://www5.ine.gub.uy/documents/CENSO%202023/Metodolog%C3%ADa%20del%20Censo%20Combinado%202023.pdf).

Uruguay's 2023 census combined field enumeration with a population register
(REPoR). Probabilistic linkage is not a pilot here: it is inside the production
of the census.

The design is stepwise, and in the order this toolkit recommends. First a
**deterministic** linkage on the statistical person identifier and date of birth.
Then a **probabilistic** method based on Fellegi–Sunter models for what remains (page 12).

**What settles a question here.** Uruguay uses a probability threshold to make a
population decision. Each person in the register is assigned a probability of
being resident in the country on the census reference date, estimated from their
traces across administrative sources — health, education and others. That
produces a ranking, and a threshold on it determines the resident population from
the register.

This is [chapter 2.7](../02_producing/thresholds-and-clustering.md)'s argument in
its strongest form: a threshold is a policy decision with consequences, taken
deliberately and documented, not a technical default. The number of people the
census counts depends on where that threshold sits, and the office says so.

## 5.2.3 Colombia: population and household registers

*The Statistical Population Base Register (REBP) 2018.*

**Source.** Departamento Administrativo Nacional de Estadística,
[*Registro Estadístico Base Población REBP 2018*](https://www.dane.gov.co/files/investigaciones/poblacion/informes-estadisticas-sociodemograficas/2021-10-01-Registro-Estadistico-Base-Poblacion-REBP-2018.pdf),
Informes de Estadística Sociodemográfica Aplicada no. 4 (2021).

DANE built a statistical population register from administrative sources and
compared it against the 2018 census. The report is valuable for its candour about
its own limitations.

On method, DANE says (page 29, our translation from Spanish):

> The integration process was carried out deterministically, owing to the
> computational capacity available at the time. This implies that, as greater
> resources and processing capacity become available, it will be necessary to
> update the integration process by applying probabilistic methods; improving the
> quality of the match with respect to duplicates, the inclusion of new records,
> and the possibility of integrating other sources that **do not have the
> identity document variable**.

**What settles a question here.** Two things.

First, an office states publicly that its choice of method was driven by
**available compute**, not by methodological preference — and names what
probabilistic methods would add. That is the honest version of a constraint every
office faces, and it is a useful precedent for writing one's own limitations
section.

Second, the last clause is the argument of
[chapter 1.2](../01_why/limits-of-single-source.md) from a national register
project: probabilistic linkage is what lets you integrate the sources that
*lack* the identifier. Deterministic linkage on a document number can only ever
reach the population that has one.

The report also notes that access to the administrative registers was obtained
through direct requests to each data custodian, requiring additional work to
standardise and harmonise the datasets, and that this could be more efficient
through interoperability arrangements within the national statistical system.
That is barrier 2 of [chapter 4.1](../04_production/adoption-challenges.md) —
access negotiated source by source — reported by an office that lived it.

## 5.2.4 Chile: social protection

*The Registro Social de Hogares, the social registry of households.*

**Source.** Ministerio de Desarrollo Social and World Bank,
[*Registro Social de Hogares de Chile*](https://www.desarrollosocialyfamilia.gob.cl/storage/docs/RSH_paper_2.pdf)
(Santiago, February 2018; ISBN 978-956-326-042-7).

A contrasting case, and the reason it is included.

The [RSH](https://www.registrosocial.gob.cl/), maintained by the Ministry of Social Development and Family,
combines information reported by households with administrative records held by the State: income, household
composition, education, health, disability and pensions. It is used to determine eligibility for subsidies and
social programmes, so a linkage error is not a slightly wrong estimate. It is a household that does or does not
receive a benefit.

Chile has a
universal national identifier, the RUN, and the system is built on it — so the
integration is largely **deterministic**. There is no Fellegi–Sunter model at the
centre of this system, and there does not need to be one.

**What settles a question here.** Probabilistic linkage is an answer to the
absence of a reliable unique identifier, not a goal in itself. Where the
identifier exists and is well populated, use it: a deterministic rule will
outperform anything in this toolkit and be far easier to explain.

But the system also has explicit provision for **foreign persons without a RUN**,
including their incorporation into the register. That detail is the whole of
[chapter 1.2](../01_why/limits-of-single-source.md)'s argument in one line: even a
universal identifier is not universal, and the population it misses is
systematic — here, foreign residents without a RUN. An identifier-based linkage
that ignores that group produces statistics that quietly exclude them.

The same gap, in a different part of the Chilean state, is behind this toolkit's
synthetic data. Health-insurance and social-security records held under a
provisional number rather than the RUN cannot be followed from one system to
another, and the synthetic registers were built to develop the probabilistic
linkage those records need ([chapter 1.2](../01_why/limits-of-single-source.md)).

## 5.2.5 Australia: population and household registers; social protection

*The Person Linkage Spine and the National Disability Data Asset.*

**Sources.** Australian Bureau of Statistics (ABS),
[Person Linkage Spine](https://www.abs.gov.au/statistics/data-integration/integrated-data/person-level-integrated-data-asset-plida/person-linkage-spine)
(November 2026) and
[National Disability Data Asset](https://www.abs.gov.au/statistics/data-integration/integrated-data/national-disability-data-asset)
(January 2026); Frazer (2020),
[*Person Spine Linkage Methodology and Maintenance*](https://doi.org/10.23889/ijpds.v5i5.1566);
Nunan and others (2024),
[*Collaborating across government agencies to combine linkage processes and algorithms to create an Australian National Linkage Spine*](https://doi.org/10.23889/ijpds.v9i5.2818);
NDDA program team, [*Responses to questions*](https://content.ndrp.org.au/hubfs/NDDA%20responses_ETA_Disability%20Data.pdf)
(May 2026); Department of Social Services,
[Council nomination page](https://engage.dss.gov.au/the-national-disability-data-asset-council-community-member-nomination/)
(2024); Australian Government,
[media release](https://ministers.treasury.gov.au/ministers/andrew-leigh-2022/media-releases/world-first-data-asset-improve-outcomes-people)
(December 2024).

### The Person Linkage Spine

Australians have no single identifier that is used across government datasets. The ABS answer is a **spine**: one
list of people, built by linking three core sources: health insurance enrolments, social security payments and the tax
register. Every other dataset is linked to the spine once, and datasets are then combined through it. The spine
is kept separate from the rest of the data, which protects privacy. It underpins the Person Level Integrated Data
Asset (PLIDA), which brings together data on health, education, income, employment and the census.

The method has changed over time. The spine was first built with staged **deterministic** linkage. The June 2026
version was built with **Splink**, the probabilistic tool used in this toolkit. The ABS says this is much more efficient
to process, "while maintaining linkage quality comparable to previous deterministic approaches".

### The National Disability Data Asset

The National Disability Data Asset (NDDA) set out to link data on people with disability held by the Australian
Government and by the states and territories. It is led by the Department of Health, Disability and Ageing, with the ABS
and the Australian Institute of Health and Welfare (AIHW).

**Governed with the people the data is about.** This is its most distinctive feature:

- A **Council** of twelve members: three from the Australian Government, three from the states and territories, three
  independent experts on disability or data, and three from the disability community.
- A **Charter** that sets out acceptable and unacceptable uses of the data. People with disability had a key role in
  writing it, and ministers endorsed it in June 2024.
- An **ethical oversight panel** of five non-government members, which advises on whether a research project should
  go ahead. The final decision stays with the institutions that hold the data.

**Linked across agencies with different methods.** The ABS and AIHW designed a joint National Linkage Spine for the
asset. It combined the deterministic algorithm of the first with the probabilistic and machine-learning algorithms of
the second, after a joint team had agreed on terms and on how to prepare the data.

**Changed by its legal basis.** Some datasets were linked, and a first release followed in December 2024. But the separate
asset depended on a 2022 data-sharing law, and in 2025 it became clear that the research could not be delivered under it.
For now the program works through two existing assets, PLIDA and AIHW's National Health Data Hub, each with its own legal
basis. The Council and the ethics panel continue.

**What settles a question here.** Four things.

First, linkage can be **shared infrastructure**. Linking each dataset once to a spine, instead of linking files in pairs for
every project, avoids repeating the work. The spine is updated at least once a year, so it also has an owner and a calendar,
as [chapter 4.2](../04_production/enabling-environment.md) recommends.

Second, a probabilistic method does not have to beat a good deterministic one on quality to be worth adopting. Here the
reported gain was in processing. The ABS page gives no error rates, so the comparison cannot be checked from what is
published there.

Third, the **legal basis** can decide the design. The method and the governance were in place, and the law still determined
which asset could be used. That is the first barrier in [chapter 4.1](../04_production/adoption-challenges.md).

Fourth, the people described in the data can have a formal say in how it is used. That goes further than consultation, and
it is an option for any linkage about a group that has reason to be cautious.

## 5.2.6 England: health; education and labour; social protection

*ECHILD, Education and Child Health Insights from Linked Data.*

**Source.** [ECHILD project website](https://www.echild.ac.uk/).

ECHILD links health, education and social care records for children in England. That makes it possible to study
questions that had been split across institutional boundaries: how health conditions affect school attainment, how
special educational needs relate to hospital contact, how children known to social care fare educationally. Access is
through a secure environment, restricted to accredited researchers working on approved public-benefit projects, under
the Five Safes framework.

**What settles a question here.** No new data was collected. The records already existed in the health system and the
education system. What ECHILD added was the link between them, and controlled conditions for using it.

## 5.2.7 New Zealand: several domains

*The Integrated Data Infrastructure (IDI).*

**Source.** Stats NZ, [Integrated data](https://www.stats.govt.nz/integrated-data/).

The IDI is a large research database that brings together administrative data from across government (education,
health, benefits and social services, migration, justice) with census and survey data, about people and households. It
has been used for work on child and youth wellbeing, on identifying need earlier, and on how contact with one public
service predicts contact with another.

**What settles a question here.** The IDI is closer to a permanent piece of statistical infrastructure than to a
project. It is maintained, updated and documented as an asset in its own right, and it supports many analyses rather
than one. That is the second of the two models in [chapter 1.2](../01_why/limits-of-single-source.md).

## What these cases have in common

**The method follows the identifiers.** Chile's register links on a national identifier and needs nothing more. The
United Kingdom and Uruguay start with deterministic rules and use a probabilistic method for what remains. Colombia used
deterministic linkage and says what it would gain by adding the other. Australia moved its spine from one to the other.

**Quality targets can be set before building.** The UK does this, and translates them into counts.

**Uncertain cases can be reviewed by people.** In the UK census, clerical review is a stage of the pipeline with staff
assigned to it.

**Limitations are published.** DANE names its computing constraint and its access problem. ONS documents that precision is
estimated from a sample rather than known. Neither weakens the work; both make it usable by someone else.
