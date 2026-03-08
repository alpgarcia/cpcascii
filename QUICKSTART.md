# cpcascii - Quick Start Guide

## Installation

1. Clone or download this repository:
```bash
git clone git@github.com:alpgarcia/cpcascii.git cpcascii
cd cpcascii
```

2. Make the script executable:
```bash
chmod +x cpcascii.py
```

3. Test it:
```bash
./cpcascii.py --version
```

## Running Tests

To verify the installation and ensure everything works correctly:

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

Or use the convenience script:

```bash
./run_tests.sh
```

## Troubleshooting

### Problem: "File not found" error

**Solution:** Check the file path and make sure the file exists:
```bash
ls -l myprogram.bas
```

### Problem: "Line too long" error

**Solution:** Split the long line into multiple shorter lines.

### Problem: Non-ASCII characters disappear

**Solution:** This is expected behavior. The tool converts UTF-8 to ASCII and 
removes characters that don't exist in ASCII. Use only standard ASCII characters 
in your BASIC code.

### Problem: Output file doesn't work in emulator

**Solution:** Make sure you used the `--amsdos` flag if your CDT/DSK tool 
requires it.

## Getting Help

- Use `--help` flag: `./cpcascii.py --help`
- Check the README.md file
