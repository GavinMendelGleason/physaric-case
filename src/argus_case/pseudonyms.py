"""Stable, keyed pseudonyms.

HMAC-SHA256 with a random 256-bit key. The key is created outside the
repository and never written to outputs. Without the key the mapping is
irreversible; with the key the same input always maps to the same pseudonym.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac
import os
from pathlib import Path
import secrets


def load_or_create_key(path: str | Path) -> bytes:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        key = bytes.fromhex(p.read_text().strip())
        if len(key) != 32:
            raise ValueError(f"pseudonym key must be 32 bytes: {p}")
        return key
    key = secrets.token_bytes(32)
    p.write_text(key.hex())
    try:
        p.chmod(0o600)
    except OSError:
        pass
    return key


@dataclass(frozen=True)
class Pseudonymizer:
    key: bytes

    def _token(self, namespace: str, value: str) -> str:
        msg = f"{namespace}\x00{value}".encode("utf-8")
        return hmac.new(self.key, msg, hashlib.sha256).hexdigest()[:16]

    def person(self, email: str) -> str:
        return "P_" + self._token("person", email.strip().lower())

    def organisation(self, domain: str) -> str:
        return "O_" + self._token("organisation", domain.strip().lower())

    def message(self, value: str) -> str:
        return "M_" + self._token("message", value)
