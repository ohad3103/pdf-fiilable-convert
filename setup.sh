#!/bin/bash
# PDF Form Filler - Setup Script
# Installs all required dependencies on macOS

echo "=========================================="
echo "PDF Form Filler - Setup"
echo "=========================================="
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed."
    echo "Please install Python 3 from: https://www.python.org/downloads/"
    echo "Or install via Homebrew: brew install python3"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed."
    echo "Installing pip..."
    python3 -m ensurepip --upgrade
fi

echo "Installing required Python libraries..."
echo ""

# Install all required libraries
pip3 install --user pypdf reportlab pandas python-bidi arabic-reshaper PyMuPDF

echo ""
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "You can now run the form filler:"
echo "  ./run.sh"
echo ""

