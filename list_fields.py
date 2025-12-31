#!/usr/bin/env python3
"""
List all form fields in a PDF.
"""

from pypdf import PdfReader

def list_pdf_fields(pdf_path):
    """List all form fields in a PDF."""
    reader = PdfReader(pdf_path)

    if "/AcroForm" in reader.trailer["/Root"]:
        if "/Fields" in reader.trailer["/Root"]["/AcroForm"]:
            fields = reader.trailer["/Root"]["/AcroForm"]["/Fields"]

            print(f"Found {len(fields)} fields in the PDF:\n")

            field_list = []
            for i, field_ref in enumerate(fields, 1):
                field = field_ref.get_object()
                field_name = field.get("/T", "Unknown")
                field_type = field.get("/FT", "Unknown")
                field_value = field.get("/V", "")

                field_list.append(field_name)
                print(f"{i}. {field_name}")
                print(f"   Type: {field_type}")
                if field_value:
                    print(f"   Value: {field_value}")
                print()

            return field_list
        else:
            print("No fields found in AcroForm")
            return []
    else:
        print("No AcroForm found in PDF")
        return []

if __name__ == "__main__":
    pdf_path = "/Users/ohad.k/Downloads/adam_fillable.pdf"
    print(f"Listing fields in: {pdf_path}\n")
    print("=" * 60)
    fields = list_pdf_fields(pdf_path)
    print("=" * 60)
    print(f"\nField names only:")
    for field in fields:
        print(f"  - {field}")
