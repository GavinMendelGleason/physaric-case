"""Deterministic identity resolution for header addresses.

Identity resolution is deliberately conservative. We merge addresses only
when a multi-token display name and the email local-parts support the merge
within the same organisation root. We do not merge on a single common first
name or across external organisations.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import re


class UnionFind:
    def __init__(self) -> None:
        self.parent: dict[str, str] = {}

    def add(self, x: str) -> None:
        self.parent.setdefault(x, x)

    def find(self, x: str) -> str:
        self.add(x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        # stable representative: lexicographically smaller root
        if rb < ra:
            ra, rb = rb, ra
        self.parent[rb] = ra


def org_root(email: str) -> str:
    domain = email.rpartition("@")[2].lower()
    if domain == "enron.com" or domain.endswith(".enron.com"):
        return "enron.com"
    return domain


def local_tokens(email: str) -> set[str]:
    local = email.rpartition("@")[0].lower()
    return {t for t in re.split(r"[^a-z0-9]+", local) if len(t) > 1}


@dataclass(frozen=True)
class IdentityStats:
    raw_addresses: int
    resolved_people: int
    merged_groups: int
    ambiguous_names: int


class IdentityResolver:
    def __init__(self) -> None:
        self.email_to_names: dict[str, set[str]] = defaultdict(set)
        self.name_to_emails: dict[str, set[str]] = defaultdict(set)

    def add(self, email: str, name: str) -> None:
        email = email.strip().lower()
        if not email:
            return
        name = name.strip().lower()
        self.email_to_names[email]
        if name:
            self.email_to_names[email].add(name)
            self.name_to_emails[name].add(email)

    def resolve(self) -> tuple[dict[str, str], IdentityStats]:
        uf = UnionFind()
        for email in self.email_to_names:
            uf.add(email)

        merged_groups = 0
        ambiguous = 0
        for name, emails in self.name_to_emails.items():
            tokens = {t for t in re.split(r"[^a-z0-9]+", name) if len(t) > 1}
            if len(tokens) < 2 or len(emails) < 2:
                continue
            by_org: dict[str, list[str]] = defaultdict(list)
            for email in emails:
                by_org[org_root(email)].append(email)
            for org, group in by_org.items():
                if len(group) < 2:
                    continue
                # Merge only if the full multi-token name is present in both
                # local-parts, in either order. This catches john.smith,
                # smith.john, john_smith, but not jsmith or a single "john".
                candidates = [e for e in group if tokens <= local_tokens(e)]
                if len(candidates) >= 2:
                    merged_groups += 1
                    first = candidates[0]
                    for other in candidates[1:]:
                        uf.union(first, other)

        representatives: dict[str, str] = {}
        groups: dict[str, list[str]] = defaultdict(list)
        for email in self.email_to_names:
            groups[uf.find(email)].append(email)
        for root, members in groups.items():
            # Use a sorted canonical address as the stable representative.
            rep = sorted(members)[0]
            for email in members:
                representatives[email] = rep
            if len(members) > 1:
                ambiguous += 1

        stats = IdentityStats(
            raw_addresses=len(self.email_to_names),
            resolved_people=len({representatives[e] for e in self.email_to_names}),
            merged_groups=merged_groups,
            ambiguous_names=ambiguous,
        )
        return representatives, stats
