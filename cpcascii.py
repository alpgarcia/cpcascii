#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# cpcascii.py
#
# Lightweight tool to convert BASIC files from UTF-8 to ASCII
#
# Features:
#  - Check for lines longer than 255 characters and abort conversion if any are
#    found
#  - Allows comments in source file (lines starting with #)
#  - Ignores blank lines in source file
#  - Ensures output lines end with carriage return (0x0D - CR)
#  - Optional AMSDOS end char (0x1A) support
#  - Post-conversion check to ensure file ends correctly
#  - Summary statistics
#
# Copyright (C) 2025-26 Alberto Pérez García-Plaza
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.
#
# Authors:
#     Alberto Pérez García-Plaza <3502941+alpgarcia@users.noreply.github.com>
#

import argparse
import os
import sys
from typing import List

COMMAND_EXAMPLES = """
Examples:
  # Basic conversion
  %(prog)s input.bas

  # Convert with custom output name
  %(prog)s input.bas -o output.bas

  # Add AMSDOS end char (0x1A)
  %(prog)s input.bas --amsdos

  # Specify output directory
  %(prog)s input.bas --output-dir ./converted
"""


def convert_to_cpcascii(
        input_file: str, output_file: str, add_amsdos: bool) -> int:
    """
    Convert a UTF-8 encoded BASIC file to ASCII, optionally adding AMSDOS end
    char (0x1A). Also checks for lines longer than 255 characters and aborts
    conversion if any are found.

    Ignores lines starting with '#' (comments) and blank lines in the input
    file.

    Args:
        input_file (str): Path to the input UTF-8 BASIC file.
        output_file (str): Path to the output ASCII BASIC file.
        add_amsdos (bool): Whether to add AMSDOS end char (0x1A) at the end of
                           the file.

    Returns:
        int: Number of lines converted.

    Raises:
        RuntimeError: If any line exceeds 255 characters after conversion.
    """

    ascii_lines: List[str] = []
    long_lines: List[(int, int, str)] = []

    # Read input file and convert lines to ASCII while checking line lengths
    with (open(input_file, "r", encoding="utf-8") as f):

        for num, line in enumerate(f, start=1):

            # Ignore comments and blank lines
            if line.lstrip().startswith("#") or line.strip() == "":
                continue

            # Convert line to ASCII, ignoring non-ASCII characters
            ascii_line: str = line.encode("ascii", "ignore")\
                                  .decode("ascii")\
                                  .rstrip("\r\n")

            # Check line length (excluding line endings)
            line_len: int = len(ascii_line)
            if line_len > 255:
                # Store line number, length, and content for error reporting
                long_lines.append((num, line_len, ascii_line))

            # If line is valid, add to output list without line endings
            # (we'll add CR later)
            ascii_lines.append(ascii_line)

    # Check if any line exceeded 255 chars, and abort if so
    num_long_lines: int = len(long_lines)
    if num_long_lines:
        print(f"[ERROR] {num_long_lines} line(s) longer than 255 characters "
              f"detected:")
        for num, length, content in long_lines:
            print(f" - Line {num} ({length} chars): {content[:60]}...")
        raise RuntimeError("Conversion aborted due to line length violations.")

    # Write output file with CR line endings and optional AMSDOS end char
    with open(output_file, "w", encoding="ascii", newline='') as out:

        for ascii_line in ascii_lines:
            out.write(ascii_line + "\r")

        if add_amsdos:
            out.write("\u001A")

    return len(ascii_lines)


def check_eof(ascii_file: str, amsdos: bool) -> None:
    """
    Post-conversion: ensure file ends with CR and, if AMSDOS, with 0x1A.
    If not correct, fix it.

    Args:
        ascii_file (str): Path to the ASCII file to check.
        amsdos (bool): Whether to check for AMSDOS end char (0x1A).
    """
    with open(ascii_file, "rb+") as f:
        # Move to end of file and check last byte(s)
        f.seek(0, os.SEEK_END)
        # tell returns the current position, which is the file size in bytes
        # If file is empty, we can't check last byte, so we skip
        if f.tell() > 0:
            f.seek(-1, os.SEEK_END)
            last_byte: bytes = f.read(1)
            needs_fix: bool = False

            # If AMSDOS, must end with 0x1A
            if amsdos:
                if last_byte != b"\x1A":
                    needs_fix = True
            else:
                if last_byte != b"\r":
                    needs_fix = True

            if needs_fix:
                print("[INFO] Fixing end of file...")
                # Remove any trailing newlines and add correct ending
                f.seek(0)
                content = f.read().rstrip(b"\r\n\x1A")
                f.seek(0)
                f.truncate()
                f.write(content)
                if amsdos:
                    f.write(b"\r\x1A")
                else:
                    f.write(b"\r")


def line_count(input_file: str) -> int:
    """Count the total number of lines in a file.

    Args:
        input_file (str): Path to the input file.

    Returns:
        int: Total number of lines in the file.
    """
    num_lines: int = 0
    with open(input_file, "r", encoding="utf-8") as f:
        for _ in f:
            num_lines += 1
    return num_lines


def file_size_str(file_path: str) -> str:
    """Return a human-readable file size string (in bytes, KBs, or MBs).

    Args:
        file_path (str): Path to the file.

    Returns:
        str: Human-readable file size (e.g., "123 bytes", "1.23 KB", "4.56 MB").

    """
    size_bytes: int = os.path.getsize(file_path)
    if size_bytes < 1024:
        return f"{size_bytes} bytes"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.2f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.2f} MB"


def parse_args():
    """Parse command-line arguments."""

    parser = argparse.ArgumentParser(
        description="Convert BASIC files from UTF-8 to ASCII, "
                    "ready for CDT/DSK tools.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=COMMAND_EXAMPLES
    )

    parser.add_argument("input", help="Input BASIC file (UTF-8 encoded)")
    parser.add_argument("-o", "--output", help="Output ASCII file path (default: <input>_ascii.bas)")
    parser.add_argument("--output-dir", help="Output directory (default: same as input file)")
    parser.add_argument("--amsdos", action="store_true",
                        help="Add AMSDOS end char (0x1A) at the end of the file")
    parser.add_argument("-q", "--quiet", action="store_true",
                        help="Suppress informational messages")
    parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")

    return parser.parse_args()


def main():
    """Main function to execute the conversion process."""

    args = parse_args()

    # Validate input file
    if not os.path.isfile(args.input):
        print(f"[ERROR] Input file '{args.input}' does not exist.",
              file=sys.stderr)
        sys.exit(1)

    # Determine output file path
    if args.output:
        output_file = args.output
    else:
        basename = os.path.splitext(os.path.basename(args.input))[0]
        output_file = f"{basename}_ascii.bas"

    # Apply output directory if specified
    if args.output_dir:
        os.makedirs(args.output_dir, exist_ok=True)
        output_file = os.path.join(args.output_dir,
                                   os.path.basename(output_file))
    elif not args.output:
        # If no output dir specified use the same dir as input
        input_dir = os.path.dirname(args.input)
        if input_dir:
            output_file = os.path.join(input_dir, output_file)

    # Perform conversion
    if not args.quiet:
        print(f"[INFO] Converting '{args.input}' to ASCII BASIC file "
              f"'{output_file}'")
        print(f"[INFO] AMSDOS end char: "
              f"{'enabled' if args.amsdos else 'disabled'}")

    try:
        n_conv_lines = convert_to_cpcascii(
            args.input, output_file, args.amsdos)

        if not args.quiet:
            print(f"[INFO] Conversion completed. {n_conv_lines} lines "
                  f"converted.")
            print("[INFO] Validating end of file...")

        check_eof(output_file, args.amsdos)

        # Print summary
        if not args.quiet:
            print()
            print("=" * 50)
            print("CONVERSION SUMMARY")
            print("=" * 50)
            print(f"Input file:           {args.input}")
            print(f"  Total lines:        {line_count(args.input)}")
            print(f"Output file:          {output_file}")
            print(f"  Converted lines:    {n_conv_lines}")
            print(f"  File size:          {file_size_str(output_file)}")
            print(f"  AMSDOS end char:    {'yes' if args.amsdos else 'no'}")
            print("=" * 50)
            print()
            print("[SUCCESS] File ready for CDT/DSK image creation.")

        sys.exit(0)

    except RuntimeError as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user. Exiting.", file=sys.stderr)
        sys.exit(130)

