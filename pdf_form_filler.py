#!/usr/bin/env python3
"""
Batch fill PDF forms from CSV/Excel file.
Each row in the CSV will create a separate filled PDF.
"""

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from bidi.algorithm import get_display
import arabic_reshaper
from io import BytesIO
import pandas as pd
import os
import re

def contains_hebrew(text):
    """Check if text contains Hebrew characters."""
    if not isinstance(text, str):
        return False
    return bool(re.search(r'[\u0590-\u05FF]', text))

def format_rtl_text(text):
    """Format text for RTL display (Hebrew/Arabic)."""
    if not isinstance(text, str):
        return str(text)
    
    if contains_hebrew(text):
        try:
            reshaped_text = arabic_reshaper.reshape(text)
            bidi_text = get_display(reshaped_text)
            return bidi_text
        except:
            return text[::-1]
    return text

def create_filled_overlay(data, page_width, page_height):
    """Create a PDF overlay with the filled data."""
    packet = BytesIO()
    can = canvas.Canvas(packet, pagesize=(page_width, page_height))
    
    # Register Hebrew-supporting font
    font_paths = [
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
    ]
    
    font_registered = False
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(TTFont('HebrewFont', font_path))
                font_name = 'HebrewFont'
                font_registered = True
                break
            except:
                continue
    
    if not font_registered:
        font_name = 'Helvetica'
    
    # Field positions (x, y, font_size, width) - Updated with all 33 fields
    field_positions = {
        "amount": (425, 696, 10, 110),
        "amount-words": (160, 696, 10, 256),
        "currency": (55, 697, 10, 37),
        "pay-reason": (99, 637, 9, 439),
        "company": (374, 564, 10, 146),
        "shuma": (268, 565, 10, 73),
        "id-number": (146, 564, 10, 110),
        "case-number": (33, 564, 10, 110),
        "street": (404, 537, 10, 110),
        "street-number": (264, 536, 10, 37),
        "city": (130, 536, 10, 110),
        "zipcode": (57, 536, 10, 37),
        "acc-number": (421, 496, 10, 110),
        "bank-name": (296, 496, 10, 110),
        "branch-address": (62, 498, 10, 183),
        "expense-type": (170, 451, 10, 365),
        "rec-name": (234, 379, 10, 292),
        "rec-street": (348, 350, 10, 183),
        "rec-street-number": (231, 350, 10, 22),
        "rec-city": (126, 351, 10, 88),
        "rec-country": (31, 351, 10, 88),
        "rec-acc-number": (428, 312, 10, 110),
        "rec-bank-name": (287, 314, 10, 110),
        "rec-bank-country": (135, 314, 10, 73),
        "rec-bank-city": (30, 315, 10, 88),
        "attached-doc": (319, 267, 10, 219),
        "realtionship-details": (257, 152, 10, 219),
        "relatioship-no": (526, 123, 10, 7),  # Checkbox
        "prepaid-no": (526, 195, 10, 7),  # Checkbox
        "relatioship-yes": (528, 155, 10, 7),  # Checkbox
        "date": (455, 54, 10, 73),
        "name": (352, 53, 10, 73),
        "role": (251, 53, 10, 73)
    }
    
    # Checkbox fields (special handling)
    checkbox_fields = ["relatioship-no", "prepaid-no", "relatioship-yes"]
    
    # Draw each field
    for field_name, value in data.items():
        if field_name in field_positions and pd.notna(value):
            x, y, font_size, width = field_positions[field_name]
            
            # Handle checkboxes differently
            if field_name in checkbox_fields:
                # For checkboxes, draw an "X" or checkmark if value is truthy
                if value and str(value).lower() in ['yes', 'true', '1', 'x', 'v', '✓']:
                    can.setFont(font_name, font_size + 2)
                    can.drawString(x, y, "✓")
                continue
            
            can.setFont(font_name, font_size)
            
            value_str = str(value)
            display_text = format_rtl_text(value_str)
            is_hebrew = contains_hebrew(value_str)
            
            # Handle multiline text
            if field_name == "pay-reason" and len(value_str) > 50:
                words = display_text.split()
                lines = []
                current_line = []
                for word in words:
                    current_line.append(word)
                    if len(' '.join(current_line)) > 50:
                        lines.append(' '.join(current_line[:-1]))
                        current_line = [word]
                if current_line:
                    lines.append(' '.join(current_line))
                
                for i, line in enumerate(lines):
                    if is_hebrew:
                        text_width = can.stringWidth(line, font_name, font_size)
                        x_pos = x + width - text_width
                    else:
                        x_pos = x
                    can.drawString(x_pos, y - (i * 12), line)
            else:
                if is_hebrew:
                    text_width = can.stringWidth(display_text, font_name, font_size)
                    x_pos = x + width - text_width
                else:
                    x_pos = x
                can.drawString(x_pos, y, display_text)
    
    can.save()
    packet.seek(0)
    return PdfReader(packet)

def fill_pdf_form(template_pdf, output_pdf, data):
    """Fill a PDF form with the provided data and flatten it (remove all fillable fields)."""
    reader = PdfReader(template_pdf)
    writer = PdfWriter()
    
    page = reader.pages[0]
    page_width = float(page.mediabox.width)
    page_height = float(page.mediabox.height)
    
    overlay_reader = create_filled_overlay(data, page_width, page_height)
    page.merge_page(overlay_reader.pages[0])
    
    # Remove all form fields (AcroForm) to make it completely non-editable
    if "/Annots" in page:
        del page["/Annots"]
    
    writer.add_page(page)
    
    # Add any additional pages without modifications
    for i in range(1, len(reader.pages)):
        additional_page = reader.pages[i]
        # Remove form fields from additional pages too
        if "/Annots" in additional_page:
            del additional_page["/Annots"]
        writer.add_page(additional_page)
    
    # Don't include AcroForm in output (removes all form field definitions)
    # writer._root_object does not get AcroForm added
    
    # Write the filled PDF (completely flattened, no fillable fields)
    with open(output_pdf, 'wb') as output_file:
        writer.write(output_file)

def batch_fill_from_csv(csv_file, template_pdf, output_dir, filename_column):
    """
    Fill multiple PDFs from a CSV file.
    
    Args:
        csv_file: Path to CSV file with form data
        template_pdf: Path to the fillable PDF template
        output_dir: Directory to save filled PDFs
        filename_column: Column name to use for output filenames
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Read CSV file
    print(f"Reading CSV file: {csv_file}")
    df = pd.read_csv(csv_file, skiprows=1)  # Skip the first "template" row
    
    print(f"\nFound {len(df)} rows to process")
    print(f"Columns: {', '.join(df.columns.tolist())}\n")
    
    # Process each row
    success_count = 0
    for idx, (index, row) in enumerate(df.iterrows()):
        try:
            # Get filename from specified column
            if filename_column in row and pd.notna(row[filename_column]):
                filename = str(row[filename_column]).strip()
            else:
                filename = f"form_{idx + 1}"
            
            # Clean filename (remove invalid characters)
            filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
            output_path = os.path.join(output_dir, f"{filename}.pdf")
            
            # Convert row to dict for form filling
            form_data = row.to_dict()
            
            # Fill the PDF
            fill_pdf_form(template_pdf, output_path, form_data)
            success_count += 1
            print(f"✅ [{idx + 1}/{len(df)}] Created: {filename}.pdf")
            
        except Exception as e:
            print(f"❌ [{idx + 1}/{len(df)}] Error processing row {idx + 1}: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n✨ Done! Successfully created {success_count}/{len(df)} PDFs")
    print(f"📁 Output directory: {output_dir}")

if __name__ == "__main__":
    # Configuration
    CSV_FILE = "/Users/adam.b/Documents/pdf-convert/form_data.csv"
    TEMPLATE_PDF = "/Users/adam.b/Documents/pdf-convert/adam_fillable.pdf"
    OUTPUT_DIR = "/Users/adam.b/Documents/pdf-convert/filled_forms"
    FILENAME_COLUMN = "form_data"  # Column to use for output filename
    
    print("=" * 60)
    print("PDF Batch Form Filler")
    print("=" * 60)
    
    if not os.path.exists(CSV_FILE):
        print(f"\n⚠️  CSV file not found: {CSV_FILE}")
        print("\nPlease create a CSV file with the following columns:")
        print("  Payment Details:")
        print("    - amount, amount-words, currency, pay-reason")
        print("  Payer Information:")
        print("    - company, shuma, id-number, case-number")
        print("    - street, street-number, city, zipcode")
        print("    - acc-number, bank-name, branch-address")
        print("  Recipient Information:")
        print("    - rec-name, rec-street, rec-street-number, rec-city, rec-country")
        print("    - rec-acc-number, rec-bank-name, rec-bank-country, rec-bank-city")
        print("  Additional:")
        print("    - expense-type, attached-doc, realtionship-details")
        print("    - relatioship-yes, relatioship-no, prepaid-no (checkboxes: yes/no)")
        print("    - date, name, role")
        print("\nTotal: 33 fields")
        print("Each row will create a separate filled PDF.")
    else:
        batch_fill_from_csv(CSV_FILE, TEMPLATE_PDF, OUTPUT_DIR, FILENAME_COLUMN)

