"""Typed epistemic validity contracts for public MicroScientist outputs."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import Literal, get_args

Correspondence = Literal["matched", "not_matched", "not_checked"]
Support = Literal["supports", "does_not_support", "unclear", "not_evaluated"]


@dataclass(frozen=True)
class ValidityContract:
    claim_id: str
    source_span: str | None
    correspondence_status: Correspondence
    support_status: Support
    scope_complete: bool
    checks_performed: tuple[str, ...]
    checks_not_performed: tuple[str, ...]
    provenance_hash: str

    def __post_init__(self) -> None:
        if not isinstance(self.claim_id, str) or not self.claim_id.strip():
            raise ValueError("claim_id is required")
        if self.source_span is not None and not isinstance(self.source_span, str):
            raise ValueError("source_span must be a string or None")
        if self.correspondence_status not in get_args(Correspondence):
            raise ValueError("unknown correspondence_status")
        if self.support_status not in get_args(Support):
            raise ValueError("unknown support_status")
        if type(self.scope_complete) is not bool:
            raise ValueError("scope_complete must be a bool")
        for checks in (self.checks_performed, self.checks_not_performed):
            if not isinstance(checks, tuple) or any(not isinstance(c, str) or not c.strip() for c in checks):
                raise ValueError("checks must be a tuple of non-empty strings")
            if len(set(checks)) != len(checks):
                raise ValueError("checks must not repeat")
        if set(self.checks_performed) & set(self.checks_not_performed):
            raise ValueError("a check cannot be both performed and not performed")
        if self.correspondence_status == "matched" and (self.source_span is None or not self.source_span.strip()):
            raise ValueError("matched correspondence requires source_span")
        if self.support_status != "not_evaluated" and "scientific_support" not in self.checks_performed:
            raise ValueError("support verdict requires scientific_support check")
        if not isinstance(self.provenance_hash, str) or len(self.provenance_hash) != 64 or any(c not in "0123456789abcdef" for c in self.provenance_hash):
            raise ValueError("provenance_hash must be lowercase SHA-256")

    @classmethod
    def correspondence_only(cls, claim_id: str, source_span: str, source_bytes: bytes) -> "ValidityContract":
        if not isinstance(source_span, str) or not source_span.strip():
            raise ValueError("source_span is required")
        if not isinstance(source_bytes, bytes):
            raise ValueError("source_bytes must be bytes")
        if source_span.encode() not in source_bytes:
            raise ValueError("source_span does not occur in source_bytes")
        return cls(claim_id, source_span, "matched", "not_evaluated", False,
                   ("byte_correspondence",), ("scientific_support", "independent_replication"),
                   sha256(source_bytes).hexdigest())

    def permits_support_promotion(self) -> bool:
        return (self.correspondence_status == "matched"
                and self.scope_complete
                and self.support_status == "supports"
                and {"byte_correspondence", "scientific_support"} <= set(self.checks_performed))
