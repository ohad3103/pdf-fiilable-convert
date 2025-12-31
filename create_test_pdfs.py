#!/usr/bin/env python3
"""
Quick test script to create a non-fillable PDF sample
"""

import sys
sys.path.insert(0, '/Users/ohad.k/Documents/Projects/pdf-convert')
from pdf_form_filler import fill_pdf_form

# Test data
test_data = {
    "amount": "15,200",
    "amount-words": "חמש עשרה אלף מאתיים",
    "currency": "ש״ח",
    "pay-reason": "מסיבת תה",
    "company": "ביזבו בע״מ",
    "shuma": "רמת גן",
    "id-number": "514520410",
    "case-number": "936353705",
    "street": "וולטר מוזס",
    "street-number": "1",
    "city": "תל אביב",
    "zipcode": "121212",
    "acc-number": "4122526254",
    "bank-name": "לאומי",
    "branch-address": "השרון 20",
    "expense-type": "שירותים מקצועיים",
    "rec-name": "Programize Hellas S.A.",
    "rec-street": "Aetideon",
    "rec-street-number": "13",
    "rec-city": "Cholargos",
    "rec-country": "יוון",
    "date": "29/12/2025",
    "name": "לירן כהן",
    "role": "VP Finance",
    "relatioship-yes": "no",
    "relatioship-no": "no",
    "prepaid-no": "no"
}

template_pdf = "/Users/ohad.k/Documents/Projects/pdf-convert/adam_fillable.pdf"
output_pdf = "/Users/ohad.k/Documents/Projects/pdf-convert/result_not_fillable.pdf"

print("Creating non-fillable test PDF...")
fill_pdf_form(template_pdf, output_pdf, test_data)
print(f"✅ Created: {output_pdf}")
print("\nThis PDF has:")
print("  ✅ Data filled in")
print("  ✅ NO form fields (completely flattened)")
print("  ✅ Cannot be edited")

