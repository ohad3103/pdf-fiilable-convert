#!/usr/bin/env python3
"""
Simple script to create a fillable PDF.
Paste your exported field code in the FIELDS section below.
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
        """Create a text form field on a PDF page."""
        page = self.writer.pages[page_num]
        page_ref = page.indirect_reference

        # Create widget annotation
        widget = DictionaryObject()

        # Set field flags
        flags = 0
        if multiline:
            flags |= 4096  # Multiline flag

        # Default appearance with alignment
        if align_right:
            da_string = f"/Helv {font_size} Tf 0 g"
            quadding = NumberObject(2)  # 2 = right-aligned
        else:
            da_string = f"/Helv {font_size} Tf 0 g"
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
            NameObject("/BS"): DictionaryObject({
                NameObject("/W"): NumberObject(0),  # Border width = 0 (no border)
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
        """Create a checkbox form field on a PDF page."""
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
            NameObject("/BS"): DictionaryObject({
                NameObject("/W"): NumberObject(0),  # Border width = 0 (no border)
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
                NameObject("/DA"): TextStringObject("/Helv 0 Tf 0 g"),
            })

            self.writer._root_object.update({
                NameObject("/AcroForm"): acro_form
            })

        return len(self.fields)


def create_fillable_pdf(input_pdf, output_pdf):
    """Create a fillable PDF with the specified fields."""
    # Read the original PDF
    reader = PdfReader(input_pdf)
    writer = PdfWriter()

    # Add all pages from the original PDF
    for page in reader.pages:
        writer.add_page(page)

    # Initialize form field builder
    form_builder = FormFieldBuilder(writer)

    # ====================================================================
    # PASTE YOUR EXPORTED FIELD CODE HERE (between the lines)
    # ====================================================================
    
    form_builder.create_text_field(0, "amount", 425, 696, 110, 15)
    form_builder.create_text_field(0, "amount-words", 160, 696, 256, 15)
    form_builder.create_text_field(0, "currency", 55, 697, 37, 15)
    form_builder.create_text_field(0, "pay-reason", 99, 637, 439, 15)
    form_builder.create_text_field(0, "company", 374, 564, 146, 15)
    form_builder.create_text_field(0, "shuma", 268, 565, 73, 15)
    form_builder.create_text_field(0, "id-number", 146, 564, 110, 15)
    form_builder.create_text_field(0, "case-number", 33, 564, 110, 15)
    form_builder.create_text_field(0, "street", 404, 537, 110, 15)
    form_builder.create_text_field(0, "street-number", 264, 536, 37, 15)
    form_builder.create_text_field(0, "city", 130, 536, 110, 15)
    form_builder.create_text_field(0, "zipcode", 57, 536, 37, 15)
    form_builder.create_text_field(0, "acc-number", 421, 496, 110, 15)
    form_builder.create_text_field(0, "bank-name", 296, 496, 110, 15)
    form_builder.create_text_field(0, "branch-address", 62, 498, 183, 15)
    form_builder.create_text_field(0, "expense-type", 170, 451, 365, 15)
    form_builder.create_text_field(0, "rec-name", 234, 379, 292, 15)
    form_builder.create_text_field(0, "rec-street", 348, 350, 183, 15)
    form_builder.create_text_field(0, "rec-street-number", 231, 350, 22, 15)
    form_builder.create_text_field(0, "rec-city", 126, 351, 88, 15)
    form_builder.create_text_field(0, "rec-country", 31, 351, 88, 15)
    form_builder.create_text_field(0, "rec-acc-number", 428, 312, 110, 15)
    form_builder.create_text_field(0, "rec-bank-name", 287, 314, 110, 15)
    form_builder.create_text_field(0, "rec-bank-country", 135, 314, 73, 15)
    form_builder.create_text_field(0, "rec-bank-city", 30, 315, 88, 15)
    form_builder.create_text_field(0, "attached-doc", 319, 267, 219, 15)
    form_builder.create_text_field(0, "realtionship-details", 257, 152, 219, 15)
    form_builder.create_checkbox(0, "relatioship-no", 526, 123, 7)
    form_builder.create_checkbox(0, "prepaid-no", 526, 195, 7)
    form_builder.create_checkbox(0, "relatioship-yes", 528, 155, 7)
    form_builder.create_text_field(0, "date", 455, 54, 73, 15)
    form_builder.create_text_field(0, "name", 352, 53, 73, 15)
    form_builder.create_text_field(0, "role", 251, 53, 73, 15)
    
    # ====================================================================
    # END OF FIELD CODE
    # ====================================================================

    # Finalize the form
    field_count = form_builder.finalize()

    # Write the fillable PDF
    with open(output_pdf, 'wb') as output_file:
        writer.write(output_file)

    print(f"\n✅ Fillable PDF created successfully!")
    print(f"   Input:  {input_pdf}")
    print(f"   Output: {output_pdf}")
    print(f"   Fields: {field_count}")


if __name__ == "__main__":
    # Configure your input and output files here
    INPUT_PDF = "/Users/ohad.k/Downloads/adam.pdf"
    OUTPUT_PDF = "/Users/ohad.k/Documents/Projects/pdf-convert/adam_fillable.pdf"
    
    print("Creating fillable PDF...")
    create_fillable_pdf(INPUT_PDF, OUTPUT_PDF)
    print("\n✨ Done! You can now open and fill the PDF.")

