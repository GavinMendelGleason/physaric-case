"""Ingest Enron headers into a pseudonymised edge table."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import sys
from typing import Iterable

import pandas as pd

from .events import is_executive
from .headers import HeaderError, HeaderRecord, email_domain, is_internal_email, parse_headers
from .identities import IdentityResolver, IdentityStats, org_root
from .pseudonyms import Pseudonymizer


@dataclass(frozen=True)
class IngestStats:
    files_seen: int
    messages_kept: int
    edges_kept: int
    duplicates: int
    skipped: int
    errors: int
    raw_addresses: int
    resolved_people: int
    merged_groups: int


def iter_maildir(maildir: str | Path) -> Iterable[Path]:
    root = Path(maildir)
    for path in root.rglob("*"):
        if path.is_file() and not path.name.startswith("."):
            yield path


def ingest(maildir: str | Path, pseudonymizer: Pseudonymizer, limit: int | None = None) -> tuple[pd.DataFrame, IngestStats]:
    resolver = IdentityResolver()
    records: list[HeaderRecord] = []
    seen_messages: set[str] = set()
    files_seen = duplicates = skipped = errors = 0

    for path in iter_maildir(maildir):
        files_seen += 1
        if limit is not None and files_seen > limit:
            break
        try:
            rec = parse_headers(path)
        except (HeaderError, OSError, UnicodeError):
            errors += 1
            continue
        if rec is None:
            skipped += 1
            continue
        canonical = rec.message_id or "|".join(
            [
                rec.sender.email,
                rec.sent_at.isoformat(),
                ",".join(sorted(r.address.email for r in rec.recipients)),
            ]
        )
        message_key = pseudonymizer.message(canonical)
        if message_key in seen_messages:
            duplicates += 1
            continue
        seen_messages.add(message_key)
        resolver.add(rec.sender.email, rec.sender.name)
        for r in rec.recipients:
            resolver.add(r.address.email, r.address.name)
        records.append(rec)
        if files_seen % 50000 == 0:
            print(f"  headers read: {files_seen:,} kept={len(records):,}", file=sys.stderr)

    reps, identity_stats = resolver.resolve()
    rows: list[dict[str, object]] = []
    for rec in records:
        canonical = rec.message_id or "|".join(
            [
                rec.sender.email,
                rec.sent_at.isoformat(),
                ",".join(sorted(r.address.email for r in rec.recipients)),
            ]
        )
        message_key = pseudonymizer.message(canonical)
        sender_email = rec.sender.email
        sender_id = pseudonymizer.person(reps.get(sender_email, sender_email))
        sender_org = pseudonymizer.organisation(org_root(sender_email))
        sender_internal = is_internal_email(sender_email)
        for r in rec.recipients:
            recipient_email = r.address.email
            if recipient_email == sender_email:
                continue
            recipient_id = pseudonymizer.person(reps.get(recipient_email, recipient_email))
            recipient_org = pseudonymizer.organisation(org_root(recipient_email))
            recipient_internal = is_internal_email(recipient_email)
            rows.append(
                {
                    "message_key": message_key,
                    "sent_at": rec.sent_at,
                    "sender_id": sender_id,
                    "recipient_id": recipient_id,
                    "recipient_type": r.kind,
                    "sender_org": sender_org,
                    "recipient_org": recipient_org,
                    "sender_internal": sender_internal,
                    "recipient_internal": recipient_internal,
                    "internal_edge": sender_internal and recipient_internal,
                    "sender_exec": is_executive(sender_email),
                    "recipient_exec": is_executive(recipient_email),
                }
            )

    events = pd.DataFrame.from_records(rows)
    if not events.empty:
        events["sent_at"] = pd.to_datetime(events["sent_at"], utc=True)
        events = events.sort_values(["sent_at", "message_key", "recipient_id"]).reset_index(drop=True)

    stats = IngestStats(
        files_seen=files_seen,
        messages_kept=len(records),
        edges_kept=len(events),
        duplicates=duplicates,
        skipped=skipped,
        errors=errors,
        raw_addresses=identity_stats.raw_addresses,
        resolved_people=identity_stats.resolved_people,
        merged_groups=identity_stats.merged_groups,
    )
    return events, stats
