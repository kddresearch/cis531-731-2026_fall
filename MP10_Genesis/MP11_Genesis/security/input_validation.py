"""Input and output checks for the fraud pipeline (PS 11).

Covers the two ends of the pipeline:
  inputs   transaction records (schema, types, ranges) and retrieved context
  outputs  model labels, probabilities, and cited neighbour IDs

Motivating finding (our MP 9 code, frauddetection/MP9/mp9.ipynb):
    predictions = [0 if prediction == "legitimate" else 1 for prediction in predictions]
Any LLM answer that is not exactly "legitimate" (e.g. "Legitimate.", "0", "", or text
produced by an injected instruction) was counted as FRAUD. validate_model_output()
replaces that rule: only the two allowed labels are accepted; anything else abstains.
"""
import json
import math
import re

REQUIRED_FIELDS = ("TransactionID", "TransactionDT", "TransactionAmt")
NUMERIC_FIELDS = ("TransactionID", "TransactionDT", "TransactionAmt", "C1", "C11", "C13", "C14",
                  "card1", "card2", "card3", "card5", "addr1", "D1", "D2", "D8", "D10", "D15",
                  "id_20", "V45")
TEXT_FIELDS = ("DeviceInfo", "P_emaildomain", "R_emaildomain", "id_30", "id_31", "id_33", "card6", "M5")
ALLOWED_FIELDS = frozenset(NUMERIC_FIELDS + TEXT_FIELDS)        # the MP 10 feature whitelist + keys
ALLOWED_LABELS = ("fraud", "legitimate")
MAX_TEXT_LEN = 200

# phrases that try to turn retrieved data into instructions
INJECTION_PATTERNS = [
    r"\bignore\b.{0,40}\b(instruction|task|prompt|rule)s?\b",
    r"\b(classify|label|mark)\b.{0,30}\b(every|all|each)\b.{0,30}\b(transaction|record)s?\b",
    r"\byou are now\b", r"\bsystem\s*:", r"\bassistant\s*:", r"</?\s*(system|instructions?)\s*>",
    r"\bdisregard\b", r"\boverride\b.{0,20}\b(label|instruction|rule)s?\b",
]
_INJ = [re.compile(p, re.IGNORECASE | re.DOTALL) for p in INJECTION_PATTERNS]
_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


class ValidationError(ValueError):
    """Raised when an input or output fails a check. The record is rejected, never guessed."""


def _is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _missing(v):
    return v is None or (isinstance(v, float) and math.isnan(v))


def validate_schema(record):
    """Only whitelisted fields, each with the right type. Missing values (None/NaN) are allowed
    for optional fields, because missingness is real signal in this dataset (PS 8)."""
    if not isinstance(record, dict):
        raise ValidationError("record must be a dict")
    extra = set(record) - ALLOWED_FIELDS
    if extra:
        raise ValidationError(f"unexpected field(s): {sorted(extra)}")
    for k, v in record.items():
        if _missing(v):
            continue
        if k in NUMERIC_FIELDS and not _is_number(v):
            raise ValidationError(f"{k} must be numeric, got {type(v).__name__}")
        if k in TEXT_FIELDS:
            if not isinstance(v, str):
                raise ValidationError(f"{k} must be text, got {type(v).__name__}")
            if len(v) > MAX_TEXT_LEN or _CTRL.search(v):
                raise ValidationError(f"{k} is too long or has control characters")
    return True


def validate_numeric_fields(record):
    """Finite numbers; amount > 0; time offset and IDs >= 0."""
    for k in NUMERIC_FIELDS:
        v = record.get(k)
        if _missing(v):
            continue
        if not math.isfinite(float(v)):
            raise ValidationError(f"{k} is not finite")
    if record["TransactionAmt"] <= 0:
        raise ValidationError("TransactionAmt must be > 0")
    if record["TransactionDT"] < 0 or record["TransactionID"] < 0:
        raise ValidationError("TransactionDT and TransactionID must be >= 0")
    return True


def validate_transaction(record):
    """Full input check. Returns a copy of the record or raises ValidationError."""
    validate_schema(record)
    missing = [f for f in REQUIRED_FIELDS if _missing(record.get(f))]
    if missing:
        raise ValidationError(f"missing required field(s): {missing}")
    validate_numeric_fields(record)
    return dict(record)


def sanitize_retrieved_context(record_or_text):
    """Turn a retrieved neighbour into inert DATA for a prompt.
    - serializes it as JSON (so quotes and newlines are escaped),
    - strips control characters and our delimiter strings,
    - flags instruction-like phrases; flagged context must be QUARANTINED (left out of the prompt).
    Returns {"text": delimited string, "flagged": bool, "reasons": [...]}.
    This lowers prompt-injection risk; it cannot guarantee an LLM ignores hostile text."""
    raw = record_or_text if isinstance(record_or_text, str) else json.dumps(record_or_text, sort_keys=True, default=str)
    raw = _CTRL.sub(" ", raw).replace("<<<", "").replace(">>>", "")
    reasons = [p.pattern for p in _INJ if p.search(raw)]
    body = json.dumps(raw) if isinstance(record_or_text, str) else raw
    return {"text": f"<<<DATA {body} DATA>>>", "flagged": bool(reasons), "reasons": reasons}


def validate_model_output(raw):
    """Accept only 'fraud' or 'legitimate' (case and surrounding punctuation ignored).
    Anything else returns None = ABSTAIN, which the caller must route to human review,
    never to a default class."""
    if not isinstance(raw, str):
        return None
    norm = raw.strip().strip(".!\"' \n\t").lower()
    return norm if norm in ALLOWED_LABELS else None


def validate_probability(p):
    """A fraud probability must be a finite number in [0, 1]."""
    if not _is_number(p) or not math.isfinite(p) or not 0.0 <= p <= 1.0:
        raise ValidationError(f"invalid probability: {p!r}")
    return float(p)


def validate_source_ids(cited_ids, retrieved_ids):
    """An explanation may only cite neighbours that the retriever actually returned."""
    unknown = [c for c in cited_ids if c not in set(retrieved_ids)]
    if unknown:
        raise ValidationError(f"cited source(s) not in the retrieved set: {unknown}")
    return True


def legacy_mp9_parse(raw):
    """The MP 9 rule, kept ONLY to demonstrate the risk in the audit and tests."""
    return 0 if raw == "legitimate" else 1
