#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# test_cpcascii.py
#
# Test suite for cpcascii.py converter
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

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

# Allow importing from project root when running unittest discover
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from cpcascii import (convert_to_cpcascii, check_eof, line_count,
                         file_size_str)


class TestCPCAscii(unittest.TestCase):
    """Test suite for UTF-8 to ASCII converter."""

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        cls.test_dir = tempfile.mkdtemp(prefix="cpcascii_test_")
        cls.output_dir = os.path.join(cls.test_dir, "output")
        os.makedirs(cls.output_dir, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        """Clean up test fixtures."""
        if os.path.exists(cls.test_dir):
            shutil.rmtree(cls.test_dir)

    def _create_test_file(self, filename: str, content: str) -> str:
        """Helper to create a test file with given content."""
        filepath = os.path.join(self.test_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return filepath

    def _read_binary(self, filepath: str) -> bytes:
        """Helper to read file as binary."""
        with open(filepath, 'rb') as f:
            return f.read()

    def test_basic_conversion(self):
        """Test basic UTF-8 to ASCII conversion."""
        input_file = self._create_test_file(
            "basic.bas",
            "10 MODE 1\n20 PRINT \"Hello\"\n30 END\n"
        )
        output_file = os.path.join(self.output_dir, "basic_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, False)

        self.assertEqual(3, lines_converted)
        self.assertTrue(os.path.exists(output_file))

        # Check content ends with CR
        content = self._read_binary(output_file)
        self.assertEqual(b'\r', content[-1:])
        self.assertNotIn(b'\x1A', content)

        # Check the content is correct
        expected_content = b'10 MODE 1\r20 PRINT "Hello"\r30 END\r'
        self.assertEqual(expected_content, content)

    def test_conversion_with_amsdos(self):
        """Test conversion with AMSDOS end character (0x1A)."""
        input_file = self._create_test_file(
            "amsdos.bas",
            "10 MODE 1\n20 END\n"
        )
        output_file = os.path.join(self.output_dir, "amsdos_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, True)

        self.assertEqual(2, lines_converted)
        self.assertTrue(os.path.exists(output_file))

        # Check file ends with AMSDOS EOF character
        content = self._read_binary(output_file)
        self.assertEqual(b'\x1A', content[-1:])

        # Check the content is correct (excluding the last byte)
        expected_content = b'10 MODE 1\r20 END\r'
        self.assertEqual(expected_content, content[:-1])

    def test_comments_are_ignored(self):
        """Test that lines starting with # are ignored."""
        input_file = self._create_test_file(
            "comments.bas",
            "# This is a comment\n10 MODE 1\n# Another comment\n20 END\n"
        )
        output_file = os.path.join(self.output_dir, "comments_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, False)

        # Only 2 lines should be converted (comments ignored)
        self.assertEqual(2, lines_converted)

        content = self._read_binary(output_file)
        self.assertNotIn(b'#', content)

        # Check the content is correct
        expected_content = b'10 MODE 1\r20 END\r'
        self.assertEqual(expected_content, content)

    def test_blank_lines_are_ignored(self):
        """Test that blank lines are ignored."""
        input_file = self._create_test_file(
            "blanks.bas",
            "10 MODE 1\n\n\n20 END\n\n"
        )
        output_file = os.path.join(self.output_dir, "blanks_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, False)

        # Only 2 lines should be converted (blank lines ignored)
        self.assertEqual(2, lines_converted)

        # Check the content is correct
        content = self._read_binary(output_file)
        expected_content = b'10 MODE 1\r20 END\r'
        self.assertEqual(expected_content, content)

    def test_empty_file(self):
        """Test conversion of empty file."""
        input_file = self._create_test_file("empty.bas", "")
        output_file = os.path.join(self.output_dir, "empty_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, False)

        self.assertEqual(0, lines_converted)
        self.assertTrue(os.path.exists(output_file))

        # File should be empty (or just have EOF char if AMSDOS)
        content = self._read_binary(output_file)
        self.assertEqual(0, len(content))

    def test_empty_file_with_amsdos(self):
        """Test conversion of empty file with AMSDOS flag."""
        input_file = self._create_test_file("empty_amsdos.bas", "")
        output_file = os.path.join(self.output_dir, "empty_amsdos_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, True)

        self.assertEqual(0, lines_converted)
        self.assertTrue(os.path.exists(output_file))

        # File should only contain AMSDOS EOF char
        content = self._read_binary(output_file)
        self.assertEqual(b'\x1A', content)

    def test_only_comments_and_blanks(self):
        """Test file with only comments and blank lines."""
        input_file = self._create_test_file(
            "only_comments.bas",
            "# Comment 1\n\n# Comment 2\n\n# Comment 3\n"
        )
        output_file = os.path.join(self.output_dir, "only_comments_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, False)

        self.assertEqual(0, lines_converted)
        self.assertTrue(os.path.exists(output_file))

        # File should be empty (or just have EOF char if AMSDOS)
        content = self._read_binary(output_file)
        self.assertEqual(0, len(content))

    def test_only_comments_and_blanks_with_amsdos(self):
        """Test file with only comments and blank lines with AMSDOS flag."""
        input_file = self._create_test_file(
            "only_comments_amsdos.bas",
            "# Comment 1\n\n# Comment 2\n\n# Comment 3\n"
        )
        output_file = os.path.join(self.output_dir, "only_comments_amsdos_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, True)

        self.assertEqual(0, lines_converted)
        self.assertTrue(os.path.exists(output_file))

        # File should only contain AMSDOS EOF char
        content = self._read_binary(output_file)
        self.assertEqual(b'\x1A', content)

    def test_line_too_long(self):
        """Test that lines longer than 255 characters raise error."""
        long_line = "10 PRINT \"" + "A" * 250 + "\"\n"
        input_file = self._create_test_file("long.bas", long_line)
        output_file = os.path.join(self.output_dir, "long_ascii.bas")

        with self.assertRaises(RuntimeError) as context:
            convert_to_cpcascii(input_file, output_file, False)

        self.assertIn("line length violations", str(context.exception))

    def test_multiple_long_lines(self):
        """Test that multiple long lines are detected."""
        content = "10 PRINT \"" + "A" * 250 + "\"\n"
        content += "20 PRINT \"" + "B" * 260 + "\"\n"
        input_file = self._create_test_file("multiple_long.bas", content)
        output_file = os.path.join(self.output_dir, "multiple_long_ascii.bas")

        with self.assertRaises(RuntimeError) as context:
            convert_to_cpcascii(input_file, output_file, False)

        self.assertIn("line length violations", str(context.exception))

    def test_utf8_characters_are_stripped(self):
        """Test that non-ASCII UTF-8 characters are removed."""
        input_file = self._create_test_file(
            "utf8.bas",
            "10 PRINT \"Hola español ñáéíóú\"\n20 PRINT \"Symbol: €\"\n"
        )
        output_file = os.path.join(self.output_dir, "utf8_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, False)

        self.assertEqual(2, lines_converted)

        content = self._read_binary(output_file)
        # UTF-8 characters should be stripped
        self.assertNotIn(b'\xc3', content)  # UTF-8 sequences
        self.assertNotIn(b'\xe2', content)  # UTF-8 sequences

        # Check the content is correct
        expected_content = b'10 PRINT "Hola espaol "\r20 PRINT "Symbol: "\r'
        self.assertEqual(expected_content, content)


    def test_carriage_return_line_endings(self):
        """Test that output uses CR (0x0D) line endings."""
        input_file = self._create_test_file(
            "crlf.bas",
            "10 MODE 1\n20 PRINT \"Test\"\n30 END\n"
        )
        output_file = os.path.join(self.output_dir, "crlf_ascii.bas")

        convert_to_cpcascii(input_file, output_file, False)

        content = self._read_binary(output_file)
        # Should have CR line endings
        self.assertIn(b'\r', content)
        # Should not have LF after CR (no CRLF)
        self.assertNotIn(b'\r\n', content)

        # Check the content is correct
        expected_content = b'10 MODE 1\r20 PRINT "Test"\r30 END\r'
        self.assertEqual(expected_content, content)

    def test_carriage_return_line_endings_with_amsdos(self):
        """Test that output uses CR line endings and ends with 0x1A when AMSDOS is enabled."""
        input_file = self._create_test_file(
            "crlf_amsdos.bas",
            "10 MODE 1\n20 PRINT \"Test\"\n30 END\n"
        )
        output_file = os.path.join(self.output_dir, "crlf_amsdos_ascii.bas")

        convert_to_cpcascii(input_file, output_file, True)

        content = self._read_binary(output_file)
        # Should have CR line endings
        self.assertIn(b'\r', content)
        # Should not have LF after CR (no CRLF)
        self.assertNotIn(b'\r\n', content)
        # Should end with AMSDOS EOF character
        self.assertEqual(b'\x1A', content[-1:])

        # Check the content is correct (excluding the last byte)
        expected_content = b'10 MODE 1\r20 PRINT "Test"\r30 END\r'
        self.assertEqual(expected_content, content[:-1])


    def test_check_eof_without_amsdos(self):
        """Test check_eof ensures file ends with CR."""
        test_file = os.path.join(self.output_dir, "eof_test.bas")
        with open(test_file, 'wb') as f:
            f.write(b'10 MODE 1\r20 END\r')

        check_eof(test_file, False)

        content = self._read_binary(test_file)
        self.assertEqual(b'\r', content[-1:])

        # Check the content is correct
        expected_content = b'10 MODE 1\r20 END\r'
        self.assertEqual(expected_content, content)

    def test_check_eof_with_amsdos(self):
        """Test check_eof ensures file ends with 0x1A."""
        test_file = os.path.join(self.output_dir, "eof_amsdos_test.bas")
        with open(test_file, 'wb') as f:
            f.write(b'10 MODE 1\r20 END\r\x1A')

        check_eof(test_file, True)

        content = self._read_binary(test_file)
        self.assertEqual(b'\x1A', content[-1:])

        # Check the content is correct (excluding the last byte)
        expected_content = b'10 MODE 1\r20 END\r'
        self.assertEqual(expected_content, content[:-1])

    def test_check_eof_fixes_wrong_ending(self):
        """Test that check_eof fixes incorrect file endings."""
        test_file = os.path.join(self.output_dir, "eof_fix_test.bas")
        # Write file with wrong ending (LF instead of CR)
        with open(test_file, 'wb') as f:
            f.write(b'10 MODE 1\n')

        check_eof(test_file, False)

        content = self._read_binary(test_file)
        self.assertEqual(b'\r', content[-1:])
        self.assertNotIn(b'\n', content)

        # Check the content is correct
        expected_content = b'10 MODE 1\r'
        self.assertEqual(expected_content, content)

    def test_line_count(self):
        """Test line_count utility function."""
        test_file = self._create_test_file(
            "linecount.bas",
            "10 MODE 1\n20 END\n"
        )

        count = line_count(test_file)
        self.assertEqual(2, count)

    def test_line_count_empty_file(self):
        """Test line_count on empty file."""
        test_file = self._create_test_file("empty_linecount.bas", "")

        count = line_count(test_file)
        self.assertEqual(0, count)

    def test_file_size_str_bytes(self):
        """Test file_size_str for small files."""
        test_file = os.path.join(self.output_dir, "size_test.bas")
        with open(test_file, 'wb') as f:
            f.write(b'A' * 100)

        size_str = file_size_str(test_file)
        self.assertEqual("100 bytes", size_str)

    def test_file_size_str_kb(self):
        """Test file_size_str for KB range files."""
        test_file = os.path.join(self.output_dir, "size_kb_test.bas")
        with open(test_file, 'wb') as f:
            f.write(b'A' * 2048)

        size_str = file_size_str(test_file)
        self.assertEqual("2.00 KB", size_str)

    def test_real_example_hello(self):
        """Test conversion of real example file (hello.bas)."""
        examples_dir = PROJECT_ROOT / "examples"
        input_file = examples_dir / "hello.bas"

        if not input_file.exists():
            self.skipTest("examples/hello.bas not found")

        output_file = os.path.join(self.output_dir, "hello_real_ascii.bas")

        lines_converted = convert_to_cpcascii(
            str(input_file), output_file, False
        )

        # Should have converted some lines (excluding comments and blanks)
        self.assertGreater(lines_converted, 0)
        self.assertTrue(os.path.exists(output_file))

        content = self._read_binary(output_file)
        self.assertEqual(b'\r', content[-1:])

    def test_real_example_graphics_with_amsdos(self):
        """Test conversion of real example file (graphics.bas) with AMSDOS."""
        examples_dir = PROJECT_ROOT / "examples"
        input_file = examples_dir / "graphics.bas"

        if not input_file.exists():
            self.skipTest("examples/graphics.bas not found")

        output_file = os.path.join(self.output_dir, "graphics_real_ascii.bas")

        lines_converted = convert_to_cpcascii(
            str(input_file), output_file, True
        )

        # Should have converted some lines (excluding comments and blanks)
        self.assertGreater(lines_converted, 0)
        self.assertTrue(os.path.exists(output_file))

        content = self._read_binary(output_file)
        self.assertEqual(b'\x1A', content[-1:])

    def test_whitespace_only_lines_are_ignored(self):
        """Test that lines with only whitespace are ignored."""
        input_file = self._create_test_file(
            "whitespace.bas",
            "10 MODE 1\n   \n\t\t\n20 END\n"
        )
        output_file = os.path.join(self.output_dir, "whitespace_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, False)

        # Only 2 lines should be converted (whitespace-only lines ignored)
        self.assertEqual(2, lines_converted)

        # Check the content is correct
        content = self._read_binary(output_file)
        expected_content = b'10 MODE 1\r20 END\r'
        self.assertEqual(expected_content, content)

    def test_mixed_line_endings_input(self):
        """Test handling of files with mixed line endings (CRLF, LF, CR)."""
        input_file = self._create_test_file(
            "mixed_endings.bas",
            "10 MODE 1\r\n20 PRINT \"Test\"\n30 GOTO 10\r40 END\n"
        )
        output_file = os.path.join(self.output_dir, "mixed_endings_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, False)

        self.assertEqual(4, lines_converted)

        # All line endings should be normalized to CR
        content = self._read_binary(output_file)
        self.assertNotIn(b'\r\n', content)
        self.assertNotIn(b'\n', content[:-1])  # Check all but last byte

        # Check the content is correct
        expected_content = b'10 MODE 1\r20 PRINT "Test"\r30 GOTO 10\r40 END\r'
        self.assertEqual(expected_content, content)

    def test_indented_comment(self):
        """Test that indented comments (with leading spaces) are ignored."""
        input_file = self._create_test_file(
            "indented_comment.bas",
            "10 MODE 1\n    # This is an indented comment\n20 END\n"
        )
        output_file = os.path.join(self.output_dir, "indented_comment_ascii.bas")

        lines_converted = convert_to_cpcascii(input_file, output_file, False)

        self.assertEqual(2, lines_converted)

        content = self._read_binary(output_file)
        self.assertNotIn(b'#', content)

        # Check the content is correct
        expected_content = b'10 MODE 1\r20 END\r'
        self.assertEqual(expected_content, content)


class TestCPCAsciiCLI(unittest.TestCase):
    """Test the main() function and CLI interface."""

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        cls.test_dir = tempfile.mkdtemp(prefix="cpcascii_cli_test_")
        cls.output_dir = os.path.join(cls.test_dir, "output")
        os.makedirs(cls.output_dir, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        """Clean up test fixtures."""
        if os.path.exists(cls.test_dir):
            shutil.rmtree(cls.test_dir)

    def _create_test_file(self, filename: str, content: str) -> str:
        """Helper to create a test file with given content."""
        filepath = os.path.join(self.test_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return filepath

    def test_cli_basic_conversion(self):
        """Test CLI with basic conversion."""
        input_file = self._create_test_file(
            "cli_test.bas",
            "10 MODE 1\n20 END\n"
        )

        # Import main and simulate command line
        from cpcascii import main
        original_argv = sys.argv
        try:
            sys.argv = [
                "cpcascii.py",
                input_file,
                "--output-dir", self.output_dir,
                "-q"  # Quiet mode to suppress output
            ]

            # Should exit with 0
            with self.assertRaises(SystemExit) as context:
                main()
            self.assertEqual(0, context.exception.code)

            # Check output file was created
            output_file = os.path.join(self.output_dir, "cli_test_ascii.bas")
            self.assertTrue(os.path.exists(output_file))

        finally:
            sys.argv = original_argv

    def test_cli_nonexistent_file(self):
        """Test CLI with nonexistent input file."""
        from cpcascii import main
        original_argv = sys.argv
        try:
            sys.argv = [
                "cpcascii.py",
                "/nonexistent/file.bas"
            ]

            # Should exit with 1
            with self.assertRaises(SystemExit) as context:
                main()
            self.assertEqual(1, context.exception.code)

        finally:
            sys.argv = original_argv


if __name__ == "__main__":
    unittest.main()

