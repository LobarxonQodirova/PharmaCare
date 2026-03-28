"""Service layer for billing operations."""

import logging
from decimal import Decimal

logger = logging.getLogger(__name__)


def populate_invoice_from_sale(invoice):
    """Copy financial figures from the linked Sale into the Invoice.

    Call this after a Sale is completed to seed the invoice totals.
    """
    sale = invoice.sale
    invoice.subtotal = sale.subtotal
    invoice.tax_amount = sale.tax_amount
    invoice.discount_amount = sale.discount_amount
    invoice.total_amount = sale.total_amount
    invoice.patient_responsibility = sale.total_amount
    invoice.save()
    logger.info(
        "Invoice %s populated from Sale %s (total: $%s)",
        invoice.invoice_number,
        sale.invoice_number,
        invoice.total_amount,
    )
    return invoice


def apply_insurance_to_invoice(invoice, approved_amount):
    """Apply an approved insurance amount to an invoice.

    Reduces the patient responsibility accordingly.
    """
    approved = Decimal(str(approved_amount))
    invoice.insurance_covered = approved
    invoice.patient_responsibility = max(
        Decimal("0.00"), invoice.total_amount - approved
    )
    invoice.save(update_fields=[
        "insurance_covered", "patient_responsibility", "updated_at",
    ])
    logger.info(
        "Insurance applied to invoice %s: $%s covered, $%s patient owes",
        invoice.invoice_number,
        invoice.insurance_covered,
        invoice.patient_responsibility,
    )
    return invoice


def calculate_copay(claim):
    """Determine the patient copay based on the insurance claim details.

    Simplified: in production this would call the insurance provider's API.
    """
    if claim.amount_approved >= claim.amount_claimed:
        return claim.copay
    shortfall = claim.amount_claimed - claim.amount_approved
    return claim.copay + shortfall
