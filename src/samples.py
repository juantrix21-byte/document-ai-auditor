VALID_INVOICE_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<Invoice>
  <ID>F001-000184</ID>
  <IssueDate>2026-07-27</IssueDate>
  <AccountingSupplierParty>
    <Party><PartyIdentification><ID>20123456789</ID></PartyIdentification>
    <PartyName><Name>Andes Industrial Supplies SAC</Name></PartyName></Party>
  </AccountingSupplierParty>
  <AccountingCustomerParty>
    <Party><PartyIdentification><ID>20987654321</ID></PartyIdentification>
    <PartyName><Name>Demo Logistics Company SAC</Name></PartyName></Party>
  </AccountingCustomerParty>
  <InvoiceLine>
    <ID>1</ID><InvoicedQuantity>10</InvoicedQuantity>
    <LineExtensionAmount>250.00</LineExtensionAmount>
    <Item><Description>Industrial safety gloves</Description></Item>
    <Price><PriceAmount>25.00</PriceAmount></Price>
  </InvoiceLine>
  <InvoiceLine>
    <ID>2</ID><InvoicedQuantity>4</InvoicedQuantity>
    <LineExtensionAmount>60.00</LineExtensionAmount>
    <Item><Description>Protective face shield</Description></Item>
    <Price><PriceAmount>15.00</PriceAmount></Price>
  </InvoiceLine>
  <LegalMonetaryTotal>
    <LineExtensionAmount>310.00</LineExtensionAmount>
    <TaxExclusiveAmount>310.00</TaxExclusiveAmount>
    <TaxInclusiveAmount>365.80</TaxInclusiveAmount>
    <PayableAmount>365.80</PayableAmount>
  </LegalMonetaryTotal>
  <TaxTotal><TaxAmount>55.80</TaxAmount></TaxTotal>
</Invoice>
"""


ANOMALOUS_INVOICE_XML = VALID_INVOICE_XML.replace(
    b"<PayableAmount>365.80</PayableAmount>",
    b"<PayableAmount>405.80</PayableAmount>",
).replace(
    b"<InvoicedQuantity>4</InvoicedQuantity>",
    b"<InvoicedQuantity>140</InvoicedQuantity>",
)

