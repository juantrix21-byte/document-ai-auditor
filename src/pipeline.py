from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from .anomaly import AnomalyResult, assess_anomaly
from .extraction import extract_document
from .validation import (
    ValidationIssue,
    document_fingerprint,
    issues_as_dicts,
    validate_document,
)


@dataclass(frozen=True)
class AuditResult:
    document: dict[str, Any]
    issues: list[ValidationIssue]
    anomaly: AnomalyResult
    fingerprint: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "document": self.document,
            "validation_issues": issues_as_dicts(self.issues),
            "anomaly": asdict(self.anomaly),
            "fingerprint": self.fingerprint,
        }


def audit_document(content: bytes, filename: str) -> AuditResult:
    document = extract_document(content, filename)
    issues = validate_document(document)
    anomaly = assess_anomaly(document)
    return AuditResult(
        document=document,
        issues=issues,
        anomaly=anomaly,
        fingerprint=document_fingerprint(document),
    )

