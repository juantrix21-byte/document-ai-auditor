import unittest

from src.extraction import extract_document
from src.pipeline import audit_document
from src.samples import ANOMALOUS_INVOICE_XML, VALID_INVOICE_XML


class DocumentAuditorTest(unittest.TestCase):
    def test_valid_xml_extracts_header_and_lines(self):
        document = extract_document(VALID_INVOICE_XML, "invoice.xml")
        self.assertEqual(document["document_number"], "F001-000184")
        self.assertEqual(len(document["lines"]), 2)
        self.assertAlmostEqual(document["total"], 365.80)

    def test_valid_sample_passes_arithmetic_controls(self):
        result = audit_document(VALID_INVOICE_XML, "invoice.xml")
        error_codes = {
            issue.code for issue in result.issues if issue.severity == "ERROR"
        }
        self.assertEqual(error_codes, set())

    def test_anomalous_sample_surfaces_inconsistencies(self):
        result = audit_document(ANOMALOUS_INVOICE_XML, "invoice.xml")
        codes = {issue.code for issue in result.issues}
        self.assertIn("PAYABLE_TOTAL_MISMATCH", codes)
        self.assertIn("LINE_ARITHMETIC_MISMATCH", codes)

    def test_fingerprint_is_deterministic(self):
        first = audit_document(VALID_INVOICE_XML, "invoice.xml")
        second = audit_document(VALID_INVOICE_XML, "invoice.xml")
        self.assertEqual(first.fingerprint, second.fingerprint)


if __name__ == "__main__":
    unittest.main()

