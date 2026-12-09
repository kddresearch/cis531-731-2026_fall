"""Privacy controls for anything that leaves the private data layers (PS 11).

Rules (see privacy_policy.md):
  - public outputs carry an allowlist of fields only; card, address, email, device and
    distance fields are dropped;
  - TransactionID is replaced by a KEYED pseudonym (HMAC-SHA256). A plain hash is not used:
    IDs are sequential integers, so anyone could hash all of them and reverse the mapping;
  - free text is redacted (emails, long digit runs, IP addresses);
  - amounts are coarsened to bands; aggregate tables suppress cells with fewer than 10 rows.
The key comes from the environment (PS11_PSEUDONYM_KEY) and is never committed.
"""
import hashlib
import hmac
import math
import os
import re

SENSITIVE_FIELDS = frozenset({
    "card1", "card2", "card3", "card4", "card5", "card6", "addr1", "addr2", "dist1", "dist2",
    "P_emaildomain", "R_emaildomain", "DeviceType", "DeviceInfo", "id_30", "id_31", "id_33"})
PUBLIC_FIELDS = ("transaction_pseudonym", "amount_band", "TransactionDT_day",
                 "true_label", "pred_label", "p_fraud")
AMOUNT_BANDS = ((0, 25), (25, 50), (50, 100), (100, 250), (250, 500), (500, 1000), (1000, math.inf))
MIN_CELL = 10

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_LONGNUM = re.compile(r"\b\d{9,}\b")


def get_key():
    key = os.environ.get("PS11_PSEUDONYM_KEY")
    if not key:
        raise RuntimeError("set PS11_PSEUDONYM_KEY (a private random string) before pseudonymizing")
    return key.encode()


def pseudonymize_identifier(identifier, key=None):
    """Stable, keyed pseudonym: same ID + same key -> same 16-hex token; unknown key -> not reversible."""
    key = key if isinstance(key, bytes) else (key.encode() if key else get_key())
    return hmac.new(key, str(identifier).encode(), hashlib.sha256).hexdigest()[:16]


def redact_text(text):
    text = _EMAIL.sub("[EMAIL]", text)
    text = _IPV4.sub("[IP]", text)
    return _LONGNUM.sub("[NUMBER]", text)


def amount_band(amount):
    for lo, hi in AMOUNT_BANDS:
        if lo <= amount < hi:
            return f"{lo}-{hi}" if hi != math.inf else f"{lo}+"
    return "unknown"


def redact_sensitive_fields(record):
    """Drop sensitive fields; redact free text in what remains."""
    out = {}
    for k, v in record.items():
        if k in SENSITIVE_FIELDS:
            continue
        out[k] = redact_text(v) if isinstance(v, str) else v
    return out


def scrub_transaction(record, key=None):
    """Private-to-shared step: sensitive fields dropped, ID pseudonymized, amount banded."""
    r = redact_sensitive_fields(record)
    if "TransactionID" in r:
        r["transaction_pseudonym"] = pseudonymize_identifier(r.pop("TransactionID"), key)
    if "TransactionAmt" in r:
        r["amount_band"] = amount_band(float(r.pop("TransactionAmt")))
    if "TransactionDT" in r:
        r["TransactionDT_day"] = int(r.pop("TransactionDT") // 86400)   # day, not second
    return r


def prepare_public_record(record, key=None):
    """Only PUBLIC_FIELDS survive (e.g. an example shown in the dashboard)."""
    r = scrub_transaction(record, key)
    return {k: r[k] for k in PUBLIC_FIELDS if k in r}


def suppress_small_cells(rows, count_key="n", min_count=MIN_CELL):
    """For aggregate tables: blank out metrics of groups smaller than min_count."""
    out = []
    for row in rows:
        row = dict(row)
        if row.get(count_key, 0) < min_count:
            row = {k: (v if k in (count_key, "cohort", "value", "system") else None) for k, v in row.items()}
            row["suppressed"] = True
        out.append(row)
    return out
