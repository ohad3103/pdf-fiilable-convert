#!/usr/bin/env python3
"""Convert PDF pages to images for viewing in browser."""

import fitz  # PyMuPDF
import os

def pdf_to_images(pdf_path, output_dir):
    """Convert PDF to images using PyMuPDF."""
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Open PDF
    print(f"Converting {pdf_path} to images...")
    pdf_document = fitz.open(pdf_path)
    
    image_paths = []
    for page_num in range(len(pdf_document)):
        # Get the page
        page = pdf_document[page_num]
        
        # Convert page to image (2x zoom for better quality)
        mat = fitz.Matrix(2, 2)
        pix = page.get_pixmap(matrix=mat)
        
        # Save the image
        image_path = os.path.join(output_dir, f'page_{page_num+1}.png')
        pix.save(image_path)
        image_paths.append(image_path)
        print(f"  Saved page {page_num+1} to {image_path}")
    
    pdf_document.close()
    return image_paths

if __name__ == "__main__":
    pdf_path = "/Users/ohad.k/Downloads/adam.pdf"
    output_dir = "/Users/ohad.k/Documents/Projects/pdf-convert/pdf_images"
    
    image_paths = pdf_to_images(pdf_path, output_dir)
    print(f"\nConverted {len(image_paths)} pages successfully!")
