"""Header-only extraction for the Enron corpus.

The case brief says: content never enters the system. This module reads bytes
until the first blank line (the header/body separator) and hands only those
bytes to the email parser. It never accesses the body, Subject, folders, or
attachments.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import getaddresses, parsedate_to_datetime
from collections import defaultdict
import re
import unicodedata
from pathlib import Path

MAX_HEADER_BYTES = 256 * 1024

# Deliberately allowed headers. Everything else is dropped before it can be
# retained. Subject, X-Folder, X-Origin, X-FileName and MIME headers are
# content-bearing and excluded.
ALLOWED_HEADERS = {
    "from",
    "to",
    "cc",
    "bcc",
    "date",
    "message-id",
    "x-from",
    "x-to",
    "x-cc",
    "x-bcc",
}
ALLOWED_HEADER_BYTES = {h.encode("ascii") for h in ALLOWED_HEADERS}

TITLE_TOKENS = {
    "mr", "mrs", "ms", "miss", "dr", "prof", "sir", "madam",
    "jr", "sr", "ii", "iii", "iv", "phd", "mba", "cpa", "esq",
}


class HeaderError(Exception):
    """A message could not be parsed safely within the header budget."""


@dataclass(frozen=True)
class Address:
    name: str
    email: str


@dataclass(frozen=True)
class Recipient:
    address: Address
    kind: str  # to | cc | bcc


@dataclass(frozen=True)
class HeaderRecord:
    message_id: str
    sent_at: datetime
    sender: Address
    recipients: tuple[Recipient, ...]
    source: str


def normalize_email(value: str) -> str:
    value = value.strip()
    value = value.strip("<> \t\r\n")
    if value.lower().startswith("mailto:"):
        value = value[7:]
    value = value.strip().lower()
    if "@" not in value:
        return ""
    local, _, domain = value.rpartition("@")
    if not local or not domain:
        return ""
    # Exchange IMCEAEX addresses are directory encodings, not usable
    # communication identities. Drop them rather than create fake people.
    if local.startswith("imceaex-") or "=" in local:
        return ""
    return f"{local}@{domain}"


def normalize_name(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    value = re.sub(r"\([^)]*\)", " ", value)
    value = re.sub(r"<[^>]*>", " ", value)
    value = re.sub(r"[^0-9a-z]+", " ", value)
    tokens = [t for t in value.split() if t and t not in TITLE_TOKENS and len(t) > 1]
    return " ".join(tokens)


def email_domain(email: str) -> str:
    return email.rpartition("@")[2].lower()


def is_internal_email(email: str) -> bool:
    domain = email_domain(email)
    return domain == "enron.com" or domain.endswith(".enron.com")


def read_header_block(path: str | Path, max_bytes: int = MAX_HEADER_BYTES) -> bytes:
    """Read only allowed header lines.

    Forbidden header fields are discarded as they are encountered, including
    their folded continuation lines. The first blank line terminates the block.
    A normal message body is never read.
    """
    buf = bytearray()
    keep = False
    with open(path, "rb") as fh:
        for line in fh:
            if line in (b"\n", b"\r\n"):
                break
            if line[:1] in (b" ", b"\t"):
                # folded continuation of the previous header
                if keep:
                    buf.extend(line)
                continue
            name = line.split(b":", 1)[0].strip().lower()
            keep = name in ALLOWED_HEADER_BYTES
            if keep:
                buf.extend(line)
            if len(buf) > max_bytes:
                raise HeaderError(f"header block exceeds {max_bytes} bytes: {path}")
        else:
            # No separator. This can be a header-only message; keep only the
            # bounded bytes we have read, never the body of a normal message.
            pass
    return bytes(buf)


def _parse_addresses(values: list[str], kind: str) -> list[Recipient]:
    seen: set[str] = set()
    out: list[Recipient] = []
    for raw in values:
        # Enron headers mix comma and semicolon separators.
        raw = raw.replace(";", ",")
        for name, email in getaddresses([raw]):
            email = normalize_email(email)
            if not email or email in seen:
                continue
            seen.add(email)
            out.append(Recipient(Address(normalize_name(name) or email.split("@")[0], email), kind))
    return out


def _parse_date(value: str) -> datetime | None:
    try:
        dt = parsedate_to_datetime(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _header_values(raw: bytes) -> dict[str, list[str]]:
    """Parse the already-filtered header block without email's address parser.

    Enron uses semicolon-separated address lists that the stdlib email parser
    can truncate. This parser keeps field values verbatim; address splitting is
    handled later by getaddresses after normalising separators.
    """
    fields: dict[str, list[str]] = defaultdict(list)
    current: str | None = None
    for line in raw.decode("utf-8", "replace").splitlines():
        if line[:1] in (" ", "\t"):
            if current is not None and fields[current]:
                fields[current][-1] += " " + line.strip()
            continue
        if ":" not in line:
            current = None
            continue
        name, value = line.split(":", 1)
        name = name.strip().lower()
        if name in ALLOWED_HEADERS:
            fields[name].append(value.strip())
            current = name
        else:
            current = None
    return dict(fields)


def parse_headers(path: str | Path) -> HeaderRecord | None:
    """Parse a single maildir file without touching its body."""
    raw = read_header_block(path)
    if not raw.strip():
        return None
    fields = _header_values(raw)
    # Only these fields are read. Do not add Subject/X-Folder here.
    sender_values = fields.get("from", []) or fields.get("x-from", [])
    sender = _parse_addresses(sender_values, "from")
    if not sender:
        return None
    to_values = fields.get("to", []) + fields.get("x-to", [])
    cc_values = fields.get("cc", []) + fields.get("x-cc", [])
    bcc_values = fields.get("bcc", []) + fields.get("x-bcc", [])
    recipients = (
        _parse_addresses(to_values, "to")
        + _parse_addresses(cc_values, "cc")
        + _parse_addresses(bcc_values, "bcc")
    )
    # de-dupe recipient email across kinds, preferring first occurrence
    dedup: list[Recipient] = []
    seen: set[str] = set()
    for r in recipients:
        if r.address.email in seen:
            continue
        seen.add(r.address.email)
        dedup.append(r)
    if not dedup:
        return None
    date_values = fields.get("date", [])
    if not date_values:
        return None
    sent_at = _parse_date(date_values[0])
    if sent_at is None:
        return None
    if not (1995 <= sent_at.year <= 2005):
        return None
    message_id = (fields.get("message-id", [""])[0]).strip()
    return HeaderRecord(
        message_id=message_id,
        sent_at=sent_at,
        sender=sender[0].address,
        recipients=tuple(dedup),
        source=str(path),
    )
