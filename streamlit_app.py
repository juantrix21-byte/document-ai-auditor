from __future__ import annotations

import json

import pandas as pd
import streamlit as st

from src.pipeline import audit_document
from src.samples import ANOMALOUS_INVOICE_XML, VALID_INVOICE_XML


st.set_page_config(page_title="Document AI Auditor", page_icon="🔎", layout="wide")

st.title("Document AI Auditor")
st.caption(
    "Structured extraction, arithmetic controls, and anomaly screening for commercial documents."
)
st.info(
    "Recruiter demo with synthetic invoices. Embedded-text PDF extraction is supported; "
    "image-only OCR is intentionally listed as future work instead of being simulated."
)

with st.sidebar:
    st.header("Document source")
    source = st.radio("Choose input", ["Built-in sample", "Upload document"])
    anomalous_sample = st.toggle("Inject suspicious values", value=False)
    uploaded = None
    if source == "Upload document":
        uploaded = st.file_uploader(
            "XML, JSON, PDF or TXT",
            type=["xml", "json", "pdf", "txt"],
        )

if source == "Built-in sample":
    content = ANOMALOUS_INVOICE_XML if anomalous_sample else VALID_INVOICE_XML
    filename = "synthetic_invoice.xml"
elif uploaded is not None:
    content = uploaded.getvalue()
    filename = uploaded.name
else:
    st.warning("Upload a supported document to start the audit.")
    st.stop()

try:
    result = audit_document(content, filename)
except Exception as exc:
    st.error(f"The document could not be processed: {exc}")
    st.stop()

error_count = sum(issue.severity == "ERROR" for issue in result.issues)
warning_count = sum(issue.severity == "WARNING" for issue in result.issues)
status = "REVIEW" if error_count or result.anomaly.is_anomaly else "PASSED"

c1, c2, c3, c4 = st.columns(4)
c1.metric("Audit decision", status)
c2.metric("Validation errors", error_count)
c3.metric("Warnings", warning_count)
c4.metric("Anomaly risk", f"{result.anomaly.score:.0%}")

document_tab, controls_tab, anomaly_tab, output_tab = st.tabs(
    ["Extracted document", "Validation controls", "Anomaly evidence", "Audit output"]
)

with document_tab:
    left, right = st.columns([1, 1.4])
    with left:
        st.subheader("Header")
        header = {
            key: value
            for key, value in result.document.items()
            if key not in {"lines"}
        }
        st.json(header)
    with right:
        st.subheader("Structured lines")
        lines = pd.DataFrame(result.document.get("lines") or [])
        if lines.empty:
            st.warning("No structured line items were extracted.")
        else:
            st.dataframe(lines, width="stretch", hide_index=True)

with controls_tab:
    st.subheader("Deterministic validation results")
    if not result.issues:
        st.success("All configured arithmetic and required-field controls passed.")
    else:
        for issue in result.issues:
            message = f"**{issue.code}** — {issue.message}"
            if issue.expected is not None or issue.observed is not None:
                message += (
                    f" Expected: `{issue.expected}` · Observed: `{issue.observed}`"
                )
            if issue.severity == "ERROR":
                st.error(message)
            else:
                st.warning(message)
    st.caption(f"Document fingerprint: `{result.fingerprint}`")

with anomaly_tab:
    if result.anomaly.is_anomaly:
        st.warning(
            "The feature profile falls outside the synthetic reference distribution. "
            "This is a review signal, not proof of fraud."
        )
    else:
        st.success("No distribution-level anomaly was detected.")
    st.dataframe(
        pd.DataFrame(
            [
                {"feature": key, "observed": round(value, 4)}
                for key, value in result.anomaly.features.items()
            ]
        ),
        width="stretch",
        hide_index=True,
    )

with output_tab:
    payload = result.as_dict()
    st.json(payload)
    st.download_button(
        "Download audit JSON",
        json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8"),
        file_name=f"audit_{result.fingerprint}.json",
        mime="application/json",
    )
