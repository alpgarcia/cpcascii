# cpcascii - UTF-8 to ASCII Converter for Amstrad CPC BASIC Files

A lightweight command-line tool to convert BASIC files from UTF-8 encoding to
ASCII format, ready to be used with CDT/DSK image creation tools for the 
Amstrad CPC.

## Features

- Converts UTF-8 encoded BASIC files to ASCII
- Validates line lengths (max 255 characters per line)
- Supports comments in source files (lines starting with `#`)
- Ignores blank lines
- Ensures proper line endings (CR - 0x0D)
- Optional AMSDOS end-of-file character (0x1A)
- Conversion summary with line counts and file size
- No external dependencies (pure Python 3)

## Installation

No installation required! Just clone the repository and run the script:

```bash
git clone git@github.com:alpgarcia/cpcascii.git
cd cpcascii
chmod +x cpcascii.py
```

## Requirements

- Python 3.6 or higher

## Usage

### Basic Usage

Convert a UTF-8 BASIC file to ASCII:

```bash
./cpcascii.py input.bas
```

This will create `input_ascii.bas` in the same directory.

### Specify Output File

```bash
./cpcascii.py input.bas -o output.bas
```

This will create `output.bas` instead of `input_ascii.bas`.

### Specify Output Directory

```bash
./cpcascii.py input.bas --output-dir ./converted
```

This will create `converted/input_ascii.bas`.

### Add AMSDOS End Character

Some Amstrad CPC tools expect files to end with the AMSDOS end-of-file 
character (0x1A):

```bash
./cpcascii.py input.bas --amsdos
```

This will append the AMSDOS end character to the output file.

### Quiet Mode

Suppress informational messages (only errors will be shown):

```bash
./cpcascii.py input.bas -q
```

This is useful for scripting or when you only want to see error messages.

### Help

```bash
./cpcascii.py --help
```

This will display a help message with all available options and usage
instructions.

## Input File Format

The input file should be a UTF-8 encoded text file with BASIC code. 
You can include:

- **Comments**: Lines starting with `#` are ignored
- **Blank lines**: Empty lines are skipped
- **BASIC code**: Standard Amstrad CPC BASIC syntax

Avoid using non-ASCII characters in your BASIC code, as they will be ignored 
during conversion. If you need to include special characters, consider using 
ASCII equivalents.

### Example Input File

```basic
# This is a comment
10 MODE 1
20 PRINT "Hello, CPC!"

# Another comment
30 FOR I=1 TO 10
40 PRINT I
50 NEXT I

60 END
```

## Output

The tool produces an ASCII file with:

- Carriage return (CR - 0x0D) line endings
- Optional AMSDOS end character (0x1A) if `--amsdos` flag is used
- All comments and blank lines removed
- UTF-8 characters converted to ASCII (non-ASCII characters are ignored)

### Conversion Summary

After conversion, you'll see a summary like this:

```
==================================================
CONVERSION SUMMARY
==================================================
Input file:           input.bas
  Total lines:        10
Output file:          input_ascii.bas
  Converted lines:    6
  File size:          125 bytes
  AMSDOS end char:    no
==================================================

[SUCCESS] File ready for CDT/DSK image creation.
```

## Line Length Validation

The tool automatically checks that no line exceeds 255 characters (Amstrad CPC
BASIC limitation). If any line is too long, the conversion will abort with an 
error message:

```
[ERROR] 1 line(s) longer than 255 characters detected:
 - Line 25 (280 chars): 10 PRINT "This is a very long line that exceeds...
```

## Use with CDT/DSK Tools

The output file is ready to be added to CDT or DSK images using tools like:

- **2cdt**: [Kevin Thacker's 2cdt](https://cpctech.cpcwiki.de/download.html)
- **iDSK**: DSK image manipulation tool [iDSK](https://github.com/cpcsdk/idsk) -
            [Fork fixed to compile in MacOS](https://github.com/jeromelesaux/idsk)
- **ABASM tools**: [ABASM dsk.py and cdt.py](https://github.com/fragarco/abasm)

## Testing

The project uses `unittest` and keeps tests under `tests/`.

### Run Tests

```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

### Run Tests with Verbose Output

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

For more details about testing, see [TESTING.md](TESTING.md).

## License

See [LICENSE](LICENSE) for details.

Copyright (C) 2025-26 [alpgarcia](https://github.com/alpgarcia/)

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

## Changelog

### Version 1.0.0 (2026-03-08)

- Initial release
- UTF-8 to ASCII conversion
- Line length validation
- Comment and blank line filtering
- AMSDOS end character support
- Conversion summary statistics

