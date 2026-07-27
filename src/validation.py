from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    severity: str
    message: str
    expected: float | str | None = None
    observed: float | str | None = None


REQUIRED_FIELDS = (
    "document_number",
    "issue_date",
    "supplier_tax_id",
    "supplier_name",
    "total",
)


def document_fingerprint(document: dict[str, Any]) -> str:
    identity = {
        "supplier_tax_id": document.get("supplier_tax_id"),
        "document_number": document.get("document_number"),
        "issue_date": document.get("issue_date"),
        "total": document.get("total"),
    }
    payload = json.dumps(identity, sort_keys=True, ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:16]


def validate_document(
    document: dict[str, Any], tolerance: float = 0.02
) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for field in REQUIRED_FIELDS:
        if document.get(field) in (None, ""):
            issues.append(
                ValidationIssue(
                    code="REQUIRED_FIELD_MISSING",
                    severity="ERROR",
                    message=f"Required field `{field}` was not extracted.",
                    observed="missing",
                )
            )

    lines = document.get("lines") or []
    valid_line_totals = [
        float(line["line_total"])
        for line in lines
        if line.get("line_total") is not None
    ]
    subtotal = document.get("subtotal")
    tax = document.get("tax")
    total = document.get("total")

    if valid_line_totals and subtotal is not None:
        calculated_subtotal = round(sum(valid_line_totals), 2)
        if abs(calculated_subtotal - float(subtotal)) > tolerance:
            issues.append(
                ValidationIssue(
                    code="LINE_TOTAL_MISMATCH",
                    severity="ERROR",
                    message="The sum of line amounts does not match the document subtotal.",
                    expected=calculated_subtotal,
                    observed=float(subtotal),
                )
            )

    if subtotal is not None and tax is not None and total is not None:
        calculated_total = round(float(subtotal) + float(tax), 2)
        if abs(calculated_total - float(total)) > tolerance:
            issues.append(
                ValidationIssue(
                    code="PAYABLE_TOTAL_MISMATCH",
                    severity="ERROR",
                    message="Subtotal plus tax does not match the payable total.",
                    expected=calculated_total,
                    observed=float(total),
                )
            )

    for position, line in enumerate(lines, start=1):
        quantity = line.get("quantity")
        unit_price = line.get("unit_price")
        line_total = line.get("line_total")
        if quantity is None or unit_price is None or line_total is None:
            issues.append(
                ValidationIssue(
                    code="INCOMPLETE_LINE",
                    severity="WARNING",
                    message=f"Line {position} cannot be fully recalculated.",
                )
            )
            continue
        expected = round(float(quantity) * float(unit_price), 2)
        if abs(expected - float(line_total)) > tolerance:
            issues.append(
                ValidationIssue(
                    code="LINE_ARITHMETIC_MISMATCH",
                    severity="ERROR",
                    message=f"Quantity times unit price is inconsistent on line {position}.",
                    expected=expected,
                    observed=float(line_total),
                )
            )

    if not lines:
        issues.append(
            ValidationIssue(
                code="NO_STRUCTURED_LINES",
                severity="WARNING",
                message="No structured invoice lines were available for item-level validation.",
            )
        )
    return issues


def issues_as_dicts(issues: list[ValidationIssue]) -> list[dict[str, Any]]:
    return [asdict(issue) for issue in issues]

