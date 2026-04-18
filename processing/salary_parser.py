"""Salary Parser — Extract and normalise salary ranges from raw salary strings.

The spiders/store layer usually captures salary as a free-form string
(e.g. France Travail's "Mensuel de 2150.0 Euros sur 12.0 mois" or
Google Jobs' "€60K–€80K a year").

This module normalises that text into two numeric columns:
    - salary_min: float | None
    - salary_max: float | None

Normalization notes:
- Values are returned as *annual equivalents* when a time unit is detectable
    (hour/day/week/month/year). For example, "14 € à 16 € l'heure" is annualised
    using a default full-time assumption.
- Currency is NOT converted (EUR vs USD etc. are treated as the same numeric unit).

Notes:
- We intentionally keep the original salary string for traceability.
- Parsing is best-effort: when unsure, we return (None, None).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional, Tuple

import pandas as pd

from processing.base_processor import BaseProcessor


_RANGE_DE_A_RE = re.compile(
    r"\bde\s+(?P<a>[€$]?\s*\d[\d\s.,]*\s*[kK]?)\s*(?:€|eur|euro|euros)?\s*(?:à|a|to|\-|–|—)\s*(?P<b>[€$]?\s*\d[\d\s.,]*\s*[kK]?)",
    flags=re.IGNORECASE,
)

_RANGE_SIMPLE_RE = re.compile(
    r"(?P<a>[€$]?\s*\d[\d\s.,]*\s*[kK]?)\s*(?:€|eur|euro|euros)?\s*(?:\-|–|—|to|à|a)\s*(?P<b>[€$]?\s*\d[\d\s.,]*\s*[kK]?)",
    flags=re.IGNORECASE,
)

_SINGLE_DE_RE = re.compile(
    r"\bde\s+(?P<a>[€$]?\s*\d[\d\s.,]*\s*[kK]?)",
    flags=re.IGNORECASE,
)

# Generic number token (used as last resort)
_NUMBER_TOKEN_RE = re.compile(r"[€$]?\s*\d[\d\s.,]*\s*[kK]?", flags=re.IGNORECASE)

# Remove trailing "sur 12 mois" / "on 12 months" fragments which are not salary amounts
_TRAILING_MONTHS_RE = re.compile(
    r"\bsur\s+\d[\d\s.,]*\s*(?:mois|month|months)\b.*$",
    flags=re.IGNORECASE,
)


# Annualisation defaults (best-effort). These values intentionally trade precision
# for consistency across sources.
DEFAULT_WEEKS_PER_YEAR = 52
DEFAULT_HOURS_PER_WEEK = 35
DEFAULT_DAYS_PER_YEAR = 220
DEFAULT_MONTHS_PER_YEAR = 12


_PERIOD_HOURLY_RE = re.compile(
    r"(?:\b(per\s*hour|an\s*hour|hourly)\b|/\s*h\b|/\s*hr\b|\bhr\b|\bl['’]?heure\b|\bpar\s*heure\b|\bhoraire\b)",
    flags=re.IGNORECASE,
)
_PERIOD_DAILY_RE = re.compile(
    r"(?:\b(per\s*day|a\s*day|daily)\b|/\s*day\b|/\s*jour\b|\bpar\s*jour\b)",
    flags=re.IGNORECASE,
)
_PERIOD_WEEKLY_RE = re.compile(
    r"(?:\b(per\s*week|a\s*week|weekly)\b|/\s*week\b|/\s*semaine\b|\bpar\s*semaine\b|\bhebdomadaire\b)",
    flags=re.IGNORECASE,
)
_PERIOD_MONTHLY_RE = re.compile(
    r"(?:\b(per\s*month|a\s*month|monthly)\b|/\s*month\b|/\s*mois\b|\bpar\s*mois\b|\bmensuel(?:le)?\b)",
    flags=re.IGNORECASE,
)
_PERIOD_YEARLY_RE = re.compile(
    r"(?:\b(per\s*year|a\s*year|yearly|annually|annual)\b|/\s*year\b|/\s*an\b|\bpar\s*an\b|\bpar\s*ann[ée]e\b|\bannuel(?:le)?\b)",
    flags=re.IGNORECASE,
)

# Used to prefer salary numbers over unrelated counts (months, hours, etc.)
_CURRENCY_CONTEXT_RE = re.compile(
    r"(?:€|\$|£|\beur\b|\beuro\b|\beuros\b|\busd\b|\bdollar\b|\bdollars\b|\bgbp\b|\bpound\b|\bpounds\b)",
    flags=re.IGNORECASE,
)

_MONTHS_COUNT_RE = re.compile(
    r"\b(?:sur|on)\s+(?P<n>\d+(?:[\.,]\d+)?)\s*(?:mois|month|months)\b",
    flags=re.IGNORECASE,
)


def _parse_number_token(token: str) -> Optional[float]:
    token = (token or "").strip()
    if token == "":
        return None

    t = token.replace("\u202f", " ").replace("\xa0", " ").strip().lower()

    multiplier = 1.0
    if t.endswith("k"):
        multiplier = 1000.0
        t = t[:-1].strip()

    # Keep only digits and separators
    t = re.sub(r"[^0-9,\.\s]", "", t)
    t = t.replace(" ", "")
    if t == "":
        return None

    # Decide decimal/thousand separators (best-effort)
    if "," in t:
        if "." in t:
            # Common European format: 2.150,50
            t = t.replace(".", "")
            t = t.replace(",", ".")
        else:
            # If exactly 3 digits after comma, it's likely thousands separator (40,000)
            parts = t.split(",")
            if len(parts) == 2 and len(parts[1]) == 3:
                t = "".join(parts)
            else:
                t = t.replace(",", ".")
    else:
        if "." in t:
            parts = t.split(".")
            # If last chunk is 3 digits and there are multiple chunks, treat dots as thousands separators
            if len(parts) > 1 and len(parts[-1]) == 3:
                t = "".join(parts)

    try:
        return float(t) * multiplier
    except ValueError:
        return None


def _detect_salary_period(text: str) -> Optional[str]:
    """Detect the salary period unit from text.

    Returns one of: hour, day, week, month, year, or None.
    """
    if not text:
        return None

    # Order matters: pick the smallest unit when multiple match.
    if _PERIOD_HOURLY_RE.search(text):
        return "hour"
    if _PERIOD_DAILY_RE.search(text):
        return "day"
    if _PERIOD_WEEKLY_RE.search(text):
        return "week"
    if _PERIOD_MONTHLY_RE.search(text):
        return "month"
    if _PERIOD_YEARLY_RE.search(text):
        return "year"
    return None


def _extract_months_per_year(text: str) -> Optional[int]:
    """Extract explicit "sur 12 mois" / "sur 13 mois" style hints.

    Only used for monthly salaries to annualise with the right number of paid months.
    """
    if not text:
        return None

    m = _MONTHS_COUNT_RE.search(text)
    if not m:
        return None

    raw = m.group("n").replace(",", ".")
    try:
        n = int(round(float(raw)))
    except ValueError:
        return None

    # Practical sanity range for "months per year".
    if 10 <= n <= 14:
        return n
    return None


def _annualisation_factor(text: str) -> float:
    """Return multiplier to convert the detected salary to an annual equivalent."""
    period = _detect_salary_period(text)

    if period == "hour":
        return float(DEFAULT_HOURS_PER_WEEK * DEFAULT_WEEKS_PER_YEAR)
    if period == "day":
        return float(DEFAULT_DAYS_PER_YEAR)
    if period == "week":
        return float(DEFAULT_WEEKS_PER_YEAR)
    if period == "month":
        months = _extract_months_per_year(text)
        return float(months if months is not None else DEFAULT_MONTHS_PER_YEAR)
    # year or unknown
    return 1.0


def _prefer_currency_adjacent_numbers(text: str) -> list[float]:
    """Extract numeric tokens that are likely money amounts.

    Heuristic: keep only numbers that have a currency symbol/word near them.
    """
    if not text:
        return []

    nums: list[float] = []
    for m in _NUMBER_TOKEN_RE.finditer(text):
        # Peek at nearby context for currency words/symbols.
        start = max(0, m.start() - 15)
        end = min(len(text), m.end() + 15)
        context = text[start:end]
        if not _CURRENCY_CONTEXT_RE.search(context):
            continue

        n = _parse_number_token(m.group(0))
        if n is not None:
            nums.append(n)

    return nums


def _apply_shared_k_if_needed(a: float, b: float, matched_text: str) -> Tuple[float, float]:
    """Handle ranges like "34-36 k€" where only one side carries the 'k'."""
    if not matched_text or (a is None or b is None):
        return a, b

    # Detect 'k' used as a thousands suffix (with or without whitespace).
    if re.search(r"\d\s*[kK]", matched_text):
        # If any side is suspiciously small, promote it to thousands.
        if a < 1000:
            a *= 1000.0
        if b < 1000:
            b *= 1000.0
    return a, b


def _parse_salary_range_raw(salary_text: Optional[str]) -> Tuple[Optional[float], Optional[float]]:
    """Parse salary text into a raw (min, max) numeric range without annualisation."""
    if salary_text is None:
        return None, None

    text = str(salary_text).strip()
    if text == "":
        return None, None

    text = text.replace("\u202f", " ").replace("\xa0", " ")
    text = text.replace("−", "-").replace("–", "-").replace("—", "-")

    # Remove trailing months piece (FT often includes "sur 12 mois")
    cleaned = _TRAILING_MONTHS_RE.sub("", text)

    # Try explicit range patterns first
    m = _RANGE_DE_A_RE.search(cleaned)
    if m:
        a = _parse_number_token(m.group("a"))
        b = _parse_number_token(m.group("b"))
        if a is not None and b is not None:
            a, b = _apply_shared_k_if_needed(a, b, m.group(0))
            return (min(a, b), max(a, b))

    m = _RANGE_SIMPLE_RE.search(cleaned)
    if m:
        a = _parse_number_token(m.group("a"))
        b = _parse_number_token(m.group("b"))
        if a is not None and b is not None:
            a, b = _apply_shared_k_if_needed(a, b, m.group(0))
            return (min(a, b), max(a, b))

    # Then single amount after "de"
    m = _SINGLE_DE_RE.search(cleaned)
    if m:
        a = _parse_number_token(m.group("a"))
        if a is not None:
            return a, a

    # Prefer currency-adjacent amounts to avoid capturing unrelated counts.
    nums = _prefer_currency_adjacent_numbers(cleaned)
    if not nums:
        tokens = _NUMBER_TOKEN_RE.findall(cleaned)
        nums = [n for n in (_parse_number_token(tok) for tok in tokens) if n is not None]

    if not nums:
        return None, None

    if len(nums) == 1:
        return nums[0], nums[0]

    # If there are 2+ numbers, take the first two (avoids picking unrelated trailing values)
    return (min(nums[0], nums[1]), max(nums[0], nums[1]))


def parse_salary_range(
    salary_text: Optional[str],
    *,
    annualize: bool = True,
) -> Tuple[Optional[float], Optional[float]]:
    """Parse salary text into (min, max) numeric values.

    Examples:
        "Mensuel de 2150.0 Euros sur 12.0 mois" -> (25800.0, 25800.0)
        "Annuel de 40000.0 Euros à 60000.0 Euros sur 12.0 mois" -> (40000.0, 60000.0)
        "14 € à 16 € l'heure" -> (25480.0, 29120.0)  # using defaults
        "€60K–€80K a year" -> (60000.0, 80000.0)

    Returns:
        (salary_min, salary_max) where either can be None.

    Args:
        annualize: When True (default), convert hourly/daily/weekly/monthly values
            to annual equivalents when a period unit is detectable.
    """
    raw_min, raw_max = _parse_salary_range_raw(salary_text)
    if not annualize:
        return raw_min, raw_max

    if raw_min is None or raw_max is None:
        return raw_min, raw_max

    text = str(salary_text)
    text = text.replace("\u202f", " ").replace("\xa0", " ")
    text = text.replace("−", "-").replace("–", "-").replace("—", "-")
    factor = _annualisation_factor(text)
    return raw_min * factor, raw_max * factor


@dataclass
class SalaryParser(BaseProcessor):
    """Adds salary_min and salary_max columns based on a raw salary string column."""

    salary_col: str = "salary"

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.salary_col not in df.columns:
            df["salary_min"] = None
            df["salary_max"] = None
            return df

        mins = []
        maxs = []
        for s in df[self.salary_col].fillna("").tolist():
            mn, mx = parse_salary_range(s)
            mins.append(mn)
            maxs.append(mx)

        df["salary_min"] = mins
        df["salary_max"] = maxs
        return df
