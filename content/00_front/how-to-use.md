# How to use this toolkit

## How the book is organised

The toolkit has seven sections, and they answer seven different questions.

| Section | The question it answers |
|:--|:--|
| **1. Why record linkage matters** | Why would a statistical office do this at all? |
| **2. Producing linked data** | How is it actually done, step by step? |
| **3. Communicating and assessing linkage quality** | How good is the result, and how do I say so? |
| **4. From pilot to production** | What has to be true for this to run every year? |
| **5. Country practices** | Who has done it, and what did they learn? |
| **6. Reference materials** | Where do I go to learn more? |
| **7. FAQ** | The questions that keep coming up. |

Section 2 is the longest by some distance, because it carries the method. Each
of its chapters pairs a narrative page with a notebook that performs that step
on the bundled data.

## What you need before you start

You do not need experience of record linkage. You will get most from the toolkit if your
team has, between its members:

- **working familiarity with Python**: reading a file, cleaning text, filtering, grouping
  and joining tables with pandas, and running a Jupyter notebook. If that is missing,
  [Building the capability](../06_reference/open-source-courses.md) suggests a route and
  free materials;
- **basic statistics**: proportions, conditional probability and confidence intervals.
  No calculus is needed;
- **knowledge of the source data**: someone who knows how the registers are collected
  and what their fields really mean;
- **someone who can speak for the legal and governance side**, because access usually
  takes longer than the analysis.

You can work through everything on the synthetic data without access to any real register.
To decide whether a real project is ready to begin, use the checklist in
[chapter 1.4](../01_why/readiness-check.md).

## Reading paths

**If you will build the pipeline**, read everything in order. Section 2 assumes
you are running the notebooks as you go, not only reading them.

**If you are responsible for the data rather than the code**, Sections 1, 3 and
4 are the ones written for you, plus chapters 2.1 (defining the use case), 2.3
(pseudonymisation) and 2.8 (evaluation). You can skip the Splink chapters and still
follow what the pipeline does and what its output means.

**If you are deciding whether to start a linkage project at all**, Section 1
makes the case and names the preconditions; Section 4 is a fair account of what
stops projects that have already started.

## Running the code

You need Python 3.10 or later. From a clone of the
[repository](https://github.com/NicolasLibuy/record-linkage-toolkit):

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

That installs JupyterLab, pandas, Splink, DuckDB and the handful of other packages
the notebooks use. Start JupyterLab from the repository folder with
`jupyter lab`, and open the notebooks from the `content` folder.

Splink runs on DuckDB in memory here, which needs no database server and no
configuration; at national scale it also runs on Spark and other
backends.

Then open any notebook and run it top to bottom. Each one is self-contained: it
reads the data in `data/`, does its work, and does not depend on you having run
a previous notebook first.

Notebooks in this book are published with their outputs already in place. Every random
step is given a fixed seed, so if you run a notebook yourself you should get the same
figures. They are checked automatically: each change to the repository runs all the
notebooks and compares the main figures with the ones quoted in the text.

`requirements.txt` lists the supported range of each package. `requirements-lock.txt`
lists the exact versions the published figures were produced with. Use the second if you
want to reproduce them exactly:

```bash
pip install -r requirements-lock.txt      # Python 3.12
```

The functions that clean the data are in `src/rltk_prep.py`. Notebook 2.2.1 builds them step
by step and the later notebooks import them, so keep the folder structure as it is.

## The data

Everything runs on two synthetic files, 30,000 and 27,000 records, with 4,500
people known to appear in both. They are raw and messy on purpose. Provenance,
schema and licence are in [`data/README.md`](../../data/README.md).

## Where this sits in the GSBPM

The [Generic Statistical Business Process Model v5.2](https://unece.github.io/GSBPM-5.2/),
endorsed by the Conference of European Statisticians, is the process framework
most statistical offices already use to describe their production. Record
linkage sits principally in sub-process **5.1 Integrate data**, but a linkage
project touches the model from the specification of needs through to evaluation.

| Toolkit section | GSBPM phase | Principal sub-processes |
|:--|:--|:--|
| 1. Why record linkage matters | 1. Specify needs | 1.1 Identify needs; 1.2 Consult and confirm needs; 1.3 Establish output objectives |
| 2. Producing linked data | 1, 2, 3 and 5 | 1.5 Check data availability and suitability; 2.2 Design variables; 2.5 Design processing and analysis; 3.2 Reuse or build processing and analysis components; **5.1 Integrate data**; 5.3 Review and validate; 5.5 Derive new variables and units; 5.8 Finalise data files |
| 3. Communicating and assessing linkage quality | 6, 7 and 8 | 6.2 Validate outputs; 6.3 Interpret and explain outputs; 6.4 Apply disclosure control; 7.5 Provide user support; 8.1 Gather evaluation inputs; 8.2 Conduct evaluation |
| 4. From pilot to production | 2, 3 and 8 | 2.6 Design production systems and workflows; 3.4 Configure workflows; 3.7 Finalise production systems; 8.3 Agree an action plan |
| 5. Country practices | End to end | Complete applications of the process in national settings |
| 6. Reference materials | Over-arching | Supports quality, metadata and methods management across phases |
| 7. FAQ | Over-arching | Supports quality, metadata and methods management across phases |

## Contributing and reporting problems

Corrections, questions and country cases are welcome. Open an issue in the
[repository](https://github.com/NicolasLibuy/record-linkage-toolkit/issues), or
see [Submit your country case](../05_practices/country-case-examples.md) for how country
practices are added.
