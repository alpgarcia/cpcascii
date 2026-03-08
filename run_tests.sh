#!/bin/bash
#
# run_tests.sh
#
# Convenience script to run unittest suite
#

set -e

echo "========================================"
echo "cpcascii unittest suite"
echo "========================================"
echo ""

python3 -m unittest discover -s tests -p "test_*.py" -v

echo ""
echo "========================================"
echo "All tests passed"
echo "========================================"
