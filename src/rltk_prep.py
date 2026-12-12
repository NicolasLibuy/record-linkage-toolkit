"""Shared preparation code for the toolkit's notebooks.

Notebook 2.2.1 builds these functions step by step and checks that its own
versions give the same result as this module. Every later notebook imports
them from here, so that the two registers, and all the chapters, are always
prepared by exactly the same code.

The cleaning suits names written in the Latin alphabet. Anything else is
removed, and a value with nothing left becomes missing: see
`count_lost_values`, and run it on your own data before relying on this.
"""

import unicodedata
from pathlib import Path

import pandas as pd
import phonetics

NAME_FIELDS = ["nombre", "ap1", "ap2"]
CLEAN = ["nombre_clean", "ap1_clean", "ap2_clean", "sexo_clean", "nac_clean"]

SEX_LABELS = {
    "M": "M", "HOMBRE": "M", "MASCULINO": "M", "MALE": "M",
    "F": "F", "MUJER": "F", "FEMENINO": "F", "FEMALE": "F",
}


# --- cleaning ----------------------------------------------------------------

def basic_text_clean(series):
    """Strip, uppercase and collapse whitespace; blank values become missing."""
    cleaned = (series.astype("string").str.strip().str.upper()
               .str.replace(r"\s+", " ", regex=True))
    return cleaned.replace("", pd.NA)


def remove_accents(value):
    """Drop combining accent marks from a single string."""
    if pd.isna(value):
        return pd.NA
    value = unicodedata.normalize("NFKD", str(value))
    return "".join(c for c in value if not unicodedata.combining(c))


def standardise_name(series):
    """Clean, strip accents, and keep only the letters A-Z and single spaces.

    A value with nothing left (a placeholder such as "." or "-", or a name in
    another script) becomes missing, not an empty string. Two empty strings
    would otherwise count as two names that agree.
    """
    cleaned = basic_text_clean(series)
    cleaned = cleaned.map(remove_accents, na_action="ignore").astype("string")
    cleaned = cleaned.str.replace(r"[^A-Z ]", "", regex=True)
    cleaned = cleaned.str.replace(r"\s+", " ", regex=True).str.strip()
    return cleaned.replace("", pd.NA)


def clean_sex(series):
    """Harmonise sex labels to F / M; anything unrecognised becomes missing."""
    return basic_text_clean(series).map(SEX_LABELS).astype("string")


def count_lost_values(raw, cleaned):
    """How many recorded values had nothing left after cleaning."""
    return int((raw.notna() & cleaned.isna()).sum())


# --- phonetic codes ----------------------------------------------------------

def dmeta_primary(value):
    """Primary Double Metaphone code, as a string. Used for blocking."""
    if pd.isna(value):
        return None
    return phonetics.dmetaphone(str(value))[0] or None


def dmeta_list(value):
    """Both Double Metaphone codes, as a list. This is the form Splink's
    comparison functions expect for a `dmeta_col_name` argument."""
    if pd.isna(value):
        return None
    return [code for code in phonetics.dmetaphone(str(value)) if code] or None


# --- loading -----------------------------------------------------------------

def prepare(df):
    """Return a copy of one register with the cleaned fields added."""
    df = df.copy()
    for col in NAME_FIELDS:
        df[f"{col}_clean"] = standardise_name(df[col])
    df["sexo_clean"] = clean_sex(df["sexo"])
    df["nac_clean"] = basic_text_clean(df["nacionalidad"])
    return df


def add_phonetic_codes(df):
    """Return a copy with Double Metaphone codes for the three name fields."""
    df = df.copy()
    for col in NAME_FIELDS:
        df[f"{col}_dm"] = df[f"{col}_clean"].map(dmeta_primary)    # for blocking
        df[f"{col}_dmeta"] = df[f"{col}_clean"].map(dmeta_list)    # for comparisons
    return df


def load_prepared(data_dir, phonetic=False):
    """Read and prepare both registers. Returns (fonasa, suseso)."""
    out = []
    for name in ("fonasa", "suseso"):
        df = prepare(pd.read_csv(Path(data_dir) / f"{name}_sample.csv", dtype=str))
        out.append(add_phonetic_codes(df) if phonetic else df)
    return tuple(out)


def model_table(df):
    """The columns Splink needs, plus the answer key for evaluation only."""
    codes = [f"{c}_{kind}" for kind in ("dm", "dmeta") for c in NAME_FIELDS]
    return df[["unique_id"] + CLEAN + codes + ["true_person_id"]].copy()


# --- scoring -----------------------------------------------------------------

def count_true_matches(left, right):
    """Number of true pairs. Possible only because this data has an answer key."""
    return len(left[["true_person_id"]].merge(right[["true_person_id"]],
                                              on="true_person_id"))


def wilson_interval(successes, n, z=1.96):
    """95% Wilson score interval for a proportion."""
    if n == 0:
        return float("nan"), float("nan")
    p = successes / n
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * (p * (1 - p) / n + z**2 / (4 * n**2)) ** 0.5 / (1 + z**2 / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def rate_with_interval(successes, n, digits=3):
    """Format a proportion with its 95% interval, e.g. '0.996 (0.991-0.998)'."""
    low, high = wilson_interval(successes, n)
    return f"{successes / n:.{digits}f} ({low:.{digits}f}-{high:.{digits}f})"
