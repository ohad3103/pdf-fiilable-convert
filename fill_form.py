#!/usr/bin/env python3
"""
Fill the PDF form with data using reportlab overlay.
"""

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from bidi.algorithm import get_display
import arabic_reshaper
from io import BytesIO
import os
import re

def contains_hebrew(text):
    """Check if text contains Hebrew characters."""
    return bool(re.search(r'[\u0590-\u05FF]', text))

def format_rtl_text(text):
    """Format text for RTL display (Hebrew/Arabic)."""
    if contains_hebrew(text):
        # Reshape Arabic/Hebrew characters and apply bidi algorithm
        try:
            reshaped_text = arabic_reshaper.reshape(text)
            bidi_text = get_display(reshaped_text)
            return bidi_text
        except:
            # Fallback: just reverse the text
            return text[::-1]
    return text

def create_filled_overlay(data, page_width, page_height):
    """Create a PDF overlay with the filled data."""
    packet = BytesIO()
    can = canvas.Canvas(packet, pagesize=(page_width, page_height))
    
    # Try to register a Hebrew-supporting font
    # We'll use DejaVuSans which supports Hebrew and is commonly available
    try:
        # Try common font paths for macOS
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
                    print(f"Using font: {font_path}")
                    break
                except:
                    continue
        
        if not font_registered:
            # Fallback to Helvetica (will show boxes for Hebrew)
            font_name = 'Helvetica'
            print("Warning: No Hebrew font found, using Helvetica (Hebrew may not display correctly)")
    except Exception as e:
        font_name = 'Helvetica'
        print(f"Font registration error: {e}")
    
    # Field positions and data mapping (x, y, font_size, width)
    field_positions = {
        "amount": (425, 696, 10, 110),
        "amount-words": (160, 696, 10, 256),
        "currency": (55, 697, 10, 37),
        "pay-reason": (73, 617, 9, 439),  # Multiline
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
        "branch-address": (62, 498, 10, 183)
    }
    
    # Draw each field
    for field_name, value in data.items():
        if field_name in field_positions:
            x, y, font_size, width = field_positions[field_name]
            can.setFont(font_name, font_size)
            
            # Format text for RTL if it contains Hebrew
            display_text = format_rtl_text(value)
            is_hebrew = contains_hebrew(value)
            
            # Handle multiline text
            if field_name == "pay-reason" and len(value) > 50:
                # Split into lines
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
                    # Always right-align for Hebrew, left-align for English
                    if is_hebrew:
                        text_width = can.stringWidth(line, font_name, font_size)
                        x_pos = x + width - text_width
                    else:
                        x_pos = x
                    can.drawString(x_pos, y - (i * 12), line)
            else:
                # Always right-align Hebrew text within the field box
                if is_hebrew:
                    text_width = can.stringWidth(display_text, font_name, font_size)
                    x_pos = x + width - text_width
                else:
                    # Left-align English/numbers
                    x_pos = x
                can.drawString(x_pos, y, display_text)
    
    can.save()
    packet.seek(0)
    return PdfReader(packet)

def fill_pdf_form(input_pdf, output_pdf, data):
    """Fill a PDF form with the provided data by overlaying text."""
    # Read the original PDF
    reader = PdfReader(input_pdf)
    writer = PdfWriter()
    
    # Get page dimensions
    page = reader.pages[0]
    page_width = float(page.mediabox.width)
    page_height = float(page.mediabox.height)
    
    print(f"Page dimensions: {page_width} x {page_height}")
    
    # Create overlay with filled data
    overlay_reader = create_filled_overlay(data, page_width, page_height)
    
    # Merge overlay with original page
    page.merge_page(overlay_reader.pages[0])
    writer.add_page(page)
    
    # Add any additional pages
    for i in range(1, len(reader.pages)):
        writer.add_page(reader.pages[i])
    
    # Write the filled PDF
    with open(output_pdf, 'wb') as output_file:
        writer.write(output_file)
    
    print(f"\n✅ PDF filled successfully!")
    print(f"   Input:  {input_pdf}")
    print(f"   Output: {output_pdf}")
    print(f"   Fields filled: {len(data)}")


if __name__ == "__main__":
    input_pdf = "/Users/ohad.k/Documents/Projects/pdf-convert/adam_fillable.pdf"
    output_pdf = "/Users/ohad.k/Documents/Projects/pdf-convert/ohad.pdf"
    
    # Your data to fill in the form (exact Hebrew text as entered)
    form_data = {
        "amount": "15,200",
        "amount-words": "חמש עשרה אלף מאתיים",
        "currency": "ש״ח",
        "pay-reason": "מסיבת תה",
        "company": "ביזבו בע״מ",
        "shuma": "12345",
        "id-number": "32943040",
        "case-number": "תיק - 123",
        "street": "וולטר מוזס",
        "street-number": "1",
        "city": "תל אביב",
        "zipcode": "121212",
        "acc-number": "555-563",
        "bank-name": "לאומי",
        "branch-address": "השרון 20"
    }
    
    print("Filling PDF form with your data...")
    fill_pdf_form(input_pdf, output_pdf, form_data)
    print("\n✨ Done! Your filled form is ready.")
