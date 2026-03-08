# Testing Guide

This project uses `unittest` only. Tests are located in `tests/`.

## Run All Tests

```bash
python3 -m unittest discover -s tests -p "test_*.py"
```

## Run with Verbose Output

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

## Run a Specific Test Class

```bash
python3 -m unittest tests.test_cpcascii.TestCPCAscii -v
```

## Run a Specific Test Method

```bash
python3 -m unittest tests.test_cpcascii.TestCPCAscii.test_empty_file -v
```

## What Is Covered

- Core conversion behavior
- AMSDOS EOF handling
- Comment/blank filtering
- Line length validation
- UTF-8 character stripping
- Corner cases including empty files
- CLI behavior and error paths

## Notes

- Use `./run_tests.sh` if you prefer a short command wrapper.
- In `unittest`, keep `assertEqual` argument order as `expected, actual`.
  Example: `self.assertEqual(2, lines_converted)`.
