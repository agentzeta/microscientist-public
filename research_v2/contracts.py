"""Typed epistemic validity contracts for public MicroScientist outputs."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import Literal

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
        if not self.claim_id.strip():
            raise ValueError("claim_id is required")
        if self.correspondence_status == "matched" and (not isinstance(self.source_span, str) or not self.source_span.strip()):
            raise ValueError("matched correspondence requires source_span")
        if self.support_status != "not_evaluated" and "scientific_support" not in self.checks_performed:
            raise ValueError("support verdict requires scientific_support check")
        if len(self.provenance_hash) != 64 or any(c not in "0123456789abcdef" for c in self.provenance_hash):
            raise ValueError("provenance_hash must be lowercase SHA-256")

    @classmethod
    def correspondence_only(cls, claim_id: str, source_span: str, source_bytes: bytes) -> "ValidityContract":
        return cls(claim_id, source_span, "matched", "not_evaluated", False,
                   ("byte_correspondence",), ("scientific_support", "independent_replication"),
                   sha256(source_bytes).hexdigest())

    def permits_support_promotion(self) -> bool:
        return (self.correspondence_status == "matched"
                and self.scope_complete
                and self.support_status == "supports"
                and "scientific_support" in self.checks_performed)
