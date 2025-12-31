#!/usr/bin/env python3
"""
Convert a PDF to a fillable PDF by adding form fields.
This version carefully positions fields based on the actual form layout.
"""

from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    DictionaryObject, ArrayObject, NameObject,
    TextStringObject, NumberObject, BooleanObject
)

class FormFieldBuilder:
    """Helper class to build form fields for a PDF."""

    def __init__(self, writer):
        self.writer = writer
        self.fields = []

    def create_text_field(self, page_num, name, x, y, width, height, font_size=10, multiline=False, align_right=True):
        """
        Create a text form field on a PDF page.

        Args:
            page_num: Page number (0-indexed)
            name: Field name
            x, y: Position coordinates (bottom-left corner)
            width, height: Field dimensions
            font_size: Font size for the field
            multiline: Whether the field supports multiple lines
            align_right: Right-align text (for Hebrew/RTL)
        """
        page = self.writer.pages[page_num]
        page_ref = page.indirect_reference

        # Create widget annotation
        widget = DictionaryObject()

        # Set field flags
        flags = 0
        if multiline:
            flags |= 4096  # Multiline flag

        # Default appearance with alignment and BLACK text color
        if align_right:
            da_string = f"/Helv {font_size} Tf 0 0 0 rg"  # RGB black
            quadding = NumberObject(2)  # 2 = right-aligned
        else:
            da_string = f"/Helv {font_size} Tf 0 0 0 rg"  # RGB black
            quadding = NumberObject(0)  # 0 = left-aligned

        widget.update({
            NameObject("/Type"): NameObject("/Annot"),
            NameObject("/Subtype"): NameObject("/Widget"),
            NameObject("/Rect"): ArrayObject([
                NumberObject(x),
                NumberObject(y),
                NumberObject(x + width),
                NumberObject(y + height)
            ]),
            NameObject("/F"): NumberObject(4),  # Print flag
            NameObject("/P"): page_ref,
            NameObject("/FT"): NameObject("/Tx"),  # Text field
            NameObject("/T"): TextStringObject(name),  # Field name
            NameObject("/V"): TextStringObject(""),  # Default value
            NameObject("/DA"): TextStringObject(da_string),  # Default appearance
            NameObject("/Q"): quadding,  # Text alignment
            NameObject("/Ff"): NumberObject(flags),  # Field flags
            NameObject("/MK"): DictionaryObject({
                NameObject("/BC"): ArrayObject([NumberObject(0), NumberObject(0), NumberObject(0)]),  # Border color (black)
                NameObject("/BG"): ArrayObject([NumberObject(1), NumberObject(1), NumberObject(1)]),  # Background color (white)
            }),
        })

        # Create indirect object for the widget
        widget_obj = self.writer._add_object(widget)

        # Add widget to page annotations
        if "/Annots" in page:
            page["/Annots"].append(widget_obj)
        else:
            page[NameObject("/Annots")] = ArrayObject([widget_obj])

        # Add to fields list
        self.fields.append(widget_obj)

        return widget_obj

    def create_checkbox(self, page_num, name, x, y, size=10):
        """
        Create a checkbox form field on a PDF page.

        Args:
            page_num: Page number (0-indexed)
            name: Field name
            x, y: Position coordinates (bottom-left corner)
            size: Checkbox size
        """
        page = self.writer.pages[page_num]
        page_ref = page.indirect_reference

        # Create widget annotation for checkbox
        widget = DictionaryObject()
        widget.update({
            NameObject("/Type"): NameObject("/Annot"),
            NameObject("/Subtype"): NameObject("/Widget"),
            NameObject("/Rect"): ArrayObject([
                NumberObject(x),
                NumberObject(y),
                NumberObject(x + size),
                NumberObject(y + size)
            ]),
            NameObject("/F"): NumberObject(4),  # Print flag
            NameObject("/P"): page_ref,
            NameObject("/FT"): NameObject("/Btn"),  # Button field
            NameObject("/T"): TextStringObject(name),
            NameObject("/V"): NameObject("/Off"),  # Default unchecked
            NameObject("/AS"): NameObject("/Off"),  # Appearance state
            NameObject("/Ff"): NumberObject(0),  # Standard checkbox
            NameObject("/H"): NameObject("/P"),  # Highlight mode
            NameObject("/MK"): DictionaryObject({
                NameObject("/BC"): ArrayObject([NumberObject(0), NumberObject(0), NumberObject(0)]),  # Border color
                NameObject("/BG"): ArrayObject([NumberObject(1), NumberObject(1), NumberObject(1)]),  # Background color
                NameObject("/CA"): TextStringObject("4"),  # Check mark (using ZapfDingbats)
            }),
        })

        # Create indirect object for the widget
        widget_obj = self.writer._add_object(widget)

        # Add widget to page annotations
        if "/Annots" in page:
            page["/Annots"].append(widget_obj)
        else:
            page[NameObject("/Annots")] = ArrayObject([widget_obj])

        # Add to fields list
        self.fields.append(widget_obj)

        return widget_obj

    def finalize(self):
        """Add AcroForm to the PDF."""
        if self.fields:
            acro_form = DictionaryObject()
            acro_form.update({
                NameObject("/Fields"): ArrayObject(self.fields),
                NameObject("/NeedAppearances"): BooleanObject(True),
                NameObject("/SigFlags"): NumberObject(3),
                NameObject("/DA"): TextStringObject("/Helv 10 Tf 0 0 0 rg"),  # Black text
            })

            self.writer._root_object.update({
                NameObject("/AcroForm"): acro_form
            })

        return len(self.fields)


def convert_to_fillable(input_pdf_path, output_pdf_path):
    """
    Convert a PDF to a fillable PDF with form fields positioned accurately.
    """
    # Read the original PDF
    reader = PdfReader(input_pdf_path)
    writer = PdfWriter()

    # Add all pages from the original PDF
    for page in reader.pages:
        writer.add_page(page)

    # Get page dimensions
    page = reader.pages[0]
    page_width = float(page.mediabox.width)
    page_height = float(page.mediabox.height)

    print(f"PDF dimensions: {page_width} x {page_height}")
    print(f"Total pages: {len(reader.pages)}")

    # Initialize form field builder
    form_builder = FormFieldBuilder(writer)

    # PAGE 1 - First page fields
    # Top table - Payer/Company details (right side of table, Hebrew is RTL)
    form_builder.create_text_field(0, "street_number", 40, page_height - 172, 80, 14, 9)
    form_builder.create_text_field(0, "street_name", 125, page_height - 172, 150, 14, 9)
    form_builder.create_text_field(0, "city", 280, page_height - 172, 100, 14, 9)
    form_builder.create_text_field(0, "postal_code", 385, page_height - 172, 80, 14, 9)
    form_builder.create_text_field(0, "country", 470, page_height - 172, 85, 14, 9)

    # Second row
    form_builder.create_text_field(0, "state", 40, page_height - 186, 80, 14, 9)
    form_builder.create_text_field(0, "company_id_num", 125, page_height - 186, 150, 14, 9)
    form_builder.create_text_field(0, "branch_name", 280, page_height - 186, 275, 14, 9)

    # Recipient details section
    form_builder.create_text_field(0, "recipient_last_name", 40, page_height - 236, 100, 14, 9)
    form_builder.create_text_field(0, "recipient_first_name", 145, page_height - 236, 100, 14, 9)
    form_builder.create_text_field(0, "recipient_id", 250, page_height - 236, 100, 14, 9)
    form_builder.create_text_field(0, "recipient_file_num", 355, page_height - 236, 100, 14, 9)
    form_builder.create_text_field(0, "recipient_account_num", 460, page_height - 236, 95, 14, 9)

    # Company/payer name and details
    form_builder.create_text_field(0, "payer_family_name", 40, page_height - 257, 515, 14, 9)

    # File number fields
    form_builder.create_text_field(0, "file_number", 40, page_height - 278, 120, 14, 9)

    # Appendix address field
    form_builder.create_text_field(0, "appendix_address", 165, page_height - 278, 210, 14, 9)

    # Ministry office details
    form_builder.create_text_field(0, "ministry_name", 380, page_height - 278, 175, 14, 9)

    # Bank details
    form_builder.create_text_field(0, "bank_name", 40, page_height - 299, 120, 14, 9)
    form_builder.create_text_field(0, "bank_account_from", 165, page_height - 299, 210, 14, 9)

    # Payment identity section
    form_builder.create_text_field(0, "payment_identity", 40, page_height - 335, 515, 14, 9)

    # Checkboxes for yes/no questions
    form_builder.create_checkbox(0, "checkbox_yes_1", 462, page_height - 365, 10)
    form_builder.create_checkbox(0, "checkbox_no_1", 497, page_height - 365, 10)

    # Second checkbox row
    form_builder.create_checkbox(0, "checkbox_yes_2", 462, page_height - 390, 10)
    form_builder.create_checkbox(0, "checkbox_no_2", 497, page_height - 390, 10)

    # PAGE 2 - Second page fields (if exists)
    if len(reader.pages) > 1:
        page2_height = float(reader.pages[1].mediabox.height)

        # Payment details table
        # Date fields with individual boxes
        form_builder.create_text_field(1, "payment_date", 460, page2_height - 200, 90, 14, 9)

        # Payer details table
        form_builder.create_text_field(1, "payer_province", 40, page2_height - 240, 100, 14, 9)
        form_builder.create_text_field(1, "payer_city_2", 145, page2_height - 240, 100, 14, 9)
        form_builder.create_text_field(1, "payer_number_2", 250, page2_height - 240, 100, 14, 9)
        form_builder.create_text_field(1, "payer_street_2", 355, page2_height - 240, 200, 14, 9)

        # Recipient account details table
        form_builder.create_text_field(1, "recipient_province", 40, page2_height - 285, 70, 14, 9)
        form_builder.create_text_field(1, "recipient_city_3", 115, page2_height - 285, 70, 14, 9)
        form_builder.create_text_field(1, "recipient_street_num", 190, page2_height - 285, 70, 14, 9)
        form_builder.create_text_field(1, "recipient_account_2", 265, page2_height - 285, 135, 14, 9)
        form_builder.create_text_field(1, "recipient_name_2", 405, page2_height - 285, 150, 14, 9)

        # Amount fields
        form_builder.create_text_field(1, "amount_in_words", 40, page2_height - 360, 515, 14, 9, multiline=True)

        # Checkboxes for payment options
        form_builder.create_checkbox(1, "checkbox_yes_page2", 525, page2_height - 400, 10)
        form_builder.create_checkbox(1, "checkbox_no_page2", 525, page2_height - 425, 10)

        # Signature section at bottom - "הצהרת המשלם" (Payer's Declaration)
        form_builder.create_text_field(1, "declaration_date", 470, 85, 85, 14, 9)
        form_builder.create_text_field(1, "declaration_signature", 355, 85, 110, 14, 9)
        form_builder.create_text_field(1, "declaration_position", 240, 85, 110, 14, 9)
        form_builder.create_text_field(1, "declaration_name", 125, 85, 110, 14, 9)
        form_builder.create_text_field(1, "declaration_id", 40, 85, 80, 14, 9)

    # Finalize the form
    field_count = form_builder.finalize()

    # Write the fillable PDF
    with open(output_pdf_path, 'wb') as output_file:
        writer.write(output_file)

    print(f"\nFillable PDF created successfully: {output_pdf_path}")
    print(f"Total form fields added: {field_count}")
    print("\nThe form fields are positioned to match the actual input areas in the form.")
    print("Fields support right-to-left (RTL) text for Hebrew input.")


if __name__ == "__main__":
    input_pdf = "/Users/ohad.k/Downloads/adam.pdf"
    output_pdf = "/Users/ohad.k/Downloads/adam_fillable.pdf"

    print("Converting PDF to fillable format...")
    print(f"Input: {input_pdf}")
    print(f"Output: {output_pdf}\n")

    convert_to_fillable(input_pdf, output_pdf)
