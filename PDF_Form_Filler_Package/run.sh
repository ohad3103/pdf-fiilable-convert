#!/bin/bash
# PDF Form Filler - Main Run Script

echo "=========================================="
echo "PDF Form Filler"
echo "=========================================="
echo ""

# Check if Python libraries are installed
python3 -c "import pypdf, reportlab, pandas, bidi, arabic_reshaper" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Required libraries not found."
    echo "Running setup first..."
    echo ""
    ./setup.sh
    echo ""
fi

# Run the main PDF filler
echo "Processing forms from form_data.csv..."
echo ""

python3 pdf_form_filler.py

echo ""
echo "=========================================="
echo "✅ Done!"
echo "=========================================="
echo ""
echo "Check the 'filled_forms' folder for your PDFs"
echo ""

