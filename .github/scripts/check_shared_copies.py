"""Check that the shared client files match across the four folders."""

import sys
from pathlib import Path

FOLDERS = ("decisions", "tech-intelligence", "ai-adoption")
# Package text, command prefixes and report footers vary by folder.
PYTHON_FILES = (
    "budget.py", "client.py", "decisions.py", "errors.py", "facts.py", "io.py",
    "ledger.py", "pricing.py", "py.typed", "testing.py", "transport.py", "validate.py",
)
TYPESCRIPT_FILES = (
    "budget.ts", "client.ts", "decisions.ts", "errors.ts", "facts.ts", "index.ts", "io.ts",
    "ledger.ts", "pricing.ts", "testing-cli.ts", "testing.ts", "transport.ts", "validate.ts",
)


def read_copy(path):
    try:
        return Path(path).read_bytes()
    except FileNotFoundError:
        print(f"::error file={path}::missing file")
    except OSError as error:
        print(f"::error file={path}::cannot read file: {error.strerror}")
    return None


def main():
    files = [f"shared/python/src/firmable_client/{name}" for name in PYTHON_FILES]
    files.extend(f"shared/typescript/src/{name}" for name in TYPESCRIPT_FILES)
    failures = 0
    for relative in files:
        reference = f"gtm/{relative}"
        expected = read_copy(reference)
        if expected is None:
            failures += 1
        for folder in FOLDERS:
            path = f"{folder}/{relative}"
            actual = read_copy(path)
            if actual is None:
                failures += 1
            elif expected is not None and actual != expected:
                failures += 1
                print(f"::error file={path}::differs from {reference}")
    if failures:
        return 1
    print(f"Compared {len(files)} files in each of {', '.join(FOLDERS)} against gtm.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
