# 📄 PDF Form Filler

Automatically fill Hebrew PDF forms from CSV data.

## 🚀 Quick Start

### 1. **Prepare Your Files**

Make sure you have:
- ✅ `adam.pdf` - Your blank PDF form
- ✅ `form_data.csv` - Your data file

### 2. **Run Setup** (First time only)

```bash
chmod +x setup.sh run.sh
./setup.sh
```

This installs all required libraries.

### 3. **Fill Your Forms**

```bash
./run.sh
```

Done! Your filled PDFs will be in the `filled_forms/` folder.

---

## 📋 CSV Format

Your `form_data.csv` should have these columns:

### Required Columns:

**Payment Details:**
- `amount` - Amount in numbers (e.g., "15,200")
- `amount-words` - Amount in words (Hebrew)
- `currency` - Currency (e.g., "ש״ח", "USD", "EUR")
- `pay-reason` - Payment reason

**Payer Information:**
- `company` - Company name
- `shuma` - Location/branch
- `id-number` - ID number
- `case-number` - Case/file number
- `street` - Street name
- `street-number` - Street number
- `city` - City
- `zipcode` - Zip/postal code
- `acc-number` - Account number
- `bank-name` - Bank name
- `branch-address` - Branch address

**Recipient Information:**
- `rec-name` - Recipient name
- `rec-street` - Recipient street
- `rec-street-number` - Street number
- `rec-city` - City
- `rec-country` - Country
- `rec-acc-number` - Account number
- `rec-bank-name` - Bank name
- `rec-bank-country` - Bank country
- `rec-bank-city` - Bank city

**Additional:**
- `expense-type` - Type of expense
- `attached-doc` - Attached documents
- `realtionship-details` - Relationship details
- `relatioship-yes` - Checkbox (yes/no)
- `relatioship-no` - Checkbox (yes/no)
- `prepaid-no` - Checkbox (yes/no)
- `date` - Date
- `name` - Name
- `role` - Role/position

**File Naming:**
- `form_data` - **This column is used as the PDF filename!**

### Example CSV:

```csv
form_data,amount,amount-words,currency,company,...
My_Form_2024,15200,חמש עשרה אלף,ש״ח,ביזבו בע״מ,...
```

---

## ✅ Checkbox Values

For checkbox fields, use:
- `yes`, `true`, `1`, `x`, `✓` - To check the box
- `no`, `false`, `0`, or empty - To leave unchecked

---

## 📁 File Structure

```
pdf-convert/
├── setup.sh              # Setup script (run once)
├── run.sh                # Main run script
├── pdf_form_filler.py    # Main program
├── adam.pdf              # Your blank PDF form
├── form_data.csv         # Your data
└── filled_forms/         # Output folder (created automatically)
```

---

## 🛠️ Requirements

- **macOS** (tested on macOS 10.15+)
- **Python 3** (auto-installed via setup)
- **Internet** (for first-time setup only)

---

## 🌍 Hebrew Support

- ✅ Full UTF-8 Hebrew support
- ✅ Right-to-left (RTL) text alignment
- ✅ Proper Hebrew character rendering
- ✅ Mixed Hebrew/English text

---

## 🔒 Output Format

**Important:** The generated PDFs are **NOT fillable** - the data is permanently "burned in":
- ✅ Data cannot be edited or changed
- ✅ Protects against tampering
- ✅ Professional, final documents
- ✅ Ready for printing or archiving

If you need editable PDFs, you would need to use the original fillable template separately.

---

## 🐛 Troubleshooting

### "Permission denied" error
```bash
chmod +x setup.sh run.sh
```

### Python not found
Install Python 3:
```bash
brew install python3
```
Or download from: https://www.python.org/downloads/

### Libraries fail to install
Try with admin rights:
```bash
sudo ./setup.sh
```

---

## 📞 Support

For issues or questions, check:
1. CSV format is correct (see example above)
2. All required columns exist
3. Hebrew text is in UTF-8 encoding

---

## 📜 License

Free to use for personal and commercial purposes.

---

**Made with ❤️ for easy PDF form filling**

