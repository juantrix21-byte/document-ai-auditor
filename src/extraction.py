from __future__ import annotations

import io
import json
import re
import xml.etree.ElementTree as ET
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _first_text(element: ET.Element, name: str) -> str | None:
    for child in element.iter():
        if _local_name(child.tag) == name and child.text:
            return child.text.strip()
    return None


def _money(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(Decimal(str(value).replace(",", "").strip()))
    except (InvalidOperation, ValueError):
        return None


def _party(root: ET.Element, container_name: str) -> dict[str, str | None]:
    container = next(
        (node for node in root.iter() if _local_name(node.tag) == container_name),
        None,
    )
    if container is None:
        return {"tax_id": None, "name": None}
    return {
        "tax_id": _first_text(container, "ID"),
        "name": _first_text(container, "Name"),
    }


def extract_xml(content: bytes) -> dict[str, Any]:
    root = ET.fromstring(content)
    lines = []
    for node in root.iter():
        if _local_name(node.tag) != "InvoiceLine":
            continue
        quantity = _money(_first_text(node, "InvoicedQuantity"))
        unit_price = _money(_first_text(node, "PriceAmount"))
        line_total = _money(_first_text(node, "LineExtensionAmount"))
        lines.append(
            {
                "description": _first_text(node, "Description") or "Unnamed item",
                "quantity": quantity,
                "unit_price": unit_price,
                "line_total": line_total,
            }
        )

    monetary_total = next(
        (node for node in root.iter() if _local_name(node.tag) == "LegalMonetaryTotal"),
        root,
    )
    tax_total = next(
        (node for node in root.iter() if _local_name(node.tag) == "TaxTotal"),
        root,
    )
    supplier = _party(root, "AccountingSupplierParty")
    customer = _party(root, "AccountingCustomerParty")
    return {
        "document_type": "INVOICE",
        "document_number": _first_text(root, "ID"),
        "issue_date": _first_text(root, "IssueDate"),
        "supplier_tax_id": supplier["tax_id"],
        "supplier_name": supplier["name"],
        "customer_tax_id": customer["tax_id"],
        "customer_name": customer["name"],
        "currency": "PEN",
        "subtotal": _money(_first_text(monetary_total, "TaxExclusiveAmount")),
        "tax": _money(_first_text(tax_total, "TaxAmount")),
        "total": _money(_first_text(monetary_total, "PayableAmount")),
        "lines": lines,
        "extraction_method": "XML structured extraction",
    }


def extract_json(content: bytes) -> dict[str, Any]:
    raw = json.loads(content.decode("utf-8"))
    lines = raw.get("lines", [])
    return {
        "document_type": raw.get("document_type", "INVOICE"),
        "document_number": raw.get("document_number"),
        "issue_date": raw.get("issue_date"),
        "supplier_tax_id": raw.get("supplier_tax_id"),
        "supplier_name": raw.get("supplier_name"),
        "customer_tax_id": raw.get("customer_tax_id"),
        "customer_name": raw.get("customer_name"),
        "currency": raw.get("currency", "PEN"),
        "subtotal": _money(raw.get("subtotal")),
        "tax": _money(raw.get("tax")),
        "total": _money(raw.get("total")),
        "lines": [
            {
                "description": line.get("description", "Unnamed item"),
                "quantity": _money(line.get("quantity")),
                "unit_price": _money(line.get("unit_price")),
                "line_total": _money(line.get("line_total")),
            }
            for line in lines
        ],
        "extraction_method": "JSON structured extraction",
    }


def extract_text(text: str, method: str = "Text pattern extraction") -> dict[str, Any]:
    def match(pattern: str) -> str | None:
        result = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
        return result.group(1).strip() if result else None

    return {
        "document_type": "INVOICE",
        "document_number": match(r"(?:invoice|factura|document)\s*(?:number|n[uú]mero|nro)?\s*[:#-]\s*([A-Z0-9-]+)"),
        "issue_date": match(r"(?:date|fecha)\s*[:#-]\s*([0-9/-]+)"),
        "supplier_tax_id": match(r"(?:supplier tax id|ruc proveedor)\s*[:#-]\s*(\d{8,15})"),
        "supplier_name": match(r"(?:supplier|proveedor)\s*[:#-]\s*(.+)"),
        "customer_tax_id": match(r"(?:customer tax id|ruc cliente)\s*[:#-]\s*(\d{8,15})"),
        "customer_name": match(r"(?:customer|cliente)\s*[:#-]\s*(.+)"),
        "currency": match(r"(?:currency|moneda)\s*[:#-]\s*([A-Z]{3})") or "PEN",
        "subtotal": _money(match(r"(?:subtotal)\s*[:#-]?\s*(?:S/|USD)?\s*([\d,.]+)")),
        "tax": _money(match(r"(?:tax|igv)\s*[:#-]?\s*(?:S/|USD)?\s*([\d,.]+)")),
        "total": _money(match(r"(?:total)\s*[:#-]?\s*(?:S/|USD)?\s*([\d,.]+)")),
        "lines": [],
        "extraction_method": method,
    }


def extract_pdf(content: bytes) -> dict[str, Any]:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(content))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    document = extract_text(text, method="PDF embedded-text extraction")
    document["raw_text_characters"] = len(text)
    return document


def extract_document(content: bytes, filename: str) -> dict[str, Any]:
    suffix = Path(filename).suffix.lower()
    if suffix == ".xml":
        return extract_xml(content)
    if suffix == ".json":
        return extract_json(content)
    if suffix == ".pdf":
        return extract_pdf(content)
    if suffix in {".txt", ".text"}:
        return extract_text(content.decode("utf-8", errors="replace"))
    raise ValueError(f"Unsupported document type: {suffix or 'unknown'}")

