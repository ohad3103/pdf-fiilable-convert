#!/bin/bash
# PDF Form Filler - Complete Package Tester
# This tests the entire setup from scratch

echo "=========================================="
echo "Testing PDF Form Filler Package"
echo "=========================================="
echo ""

# Create test directory
TEST_DIR="/tmp/pdf_form_filler_test"
echo "Creating test directory: $TEST_DIR"
rm -rf "$TEST_DIR"
mkdir -p "$TEST_DIR"
cd "$TEST_DIR"

# Copy all necessary files
echo "Copying files..."
cp /Users/ohad.k/Documents/Projects/pdf-convert/setup.sh .
cp /Users/ohad.k/Documents/Projects/pdf-convert/run.sh .
cp /Users/ohad.k/Documents/Projects/pdf-convert/pdf_form_filler.py .
cp /Users/ohad.k/Documents/Projects/pdf-convert/adam.pdf .
cp /Users/ohad.k/Documents/Projects/pdf-convert/form_data_template.csv ./form_data.csv
cp /Users/ohad.k/Documents/Projects/pdf-convert/README.md .

# Make scripts executable
chmod +x setup.sh run.sh

echo ""
echo "Files copied successfully!"
echo ""
echo "Contents:"
ls -lh
echo ""

# Run setup
echo "Running setup..."
./setup.sh

echo ""
echo "Setup complete! You can now test with:"
echo "  cd $TEST_DIR"
echo "  ./run.sh"
echo ""

