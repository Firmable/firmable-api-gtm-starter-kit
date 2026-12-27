"""Check the Python and TypeScript client examples without making API calls."""

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
COMMANDS = [
    [sys.executable, "docs/examples/client_quickstart.py"],
    ["node", "docs/examples/client-quickstart.mjs"],
]


def run(args: list[str]) -> list[subprocess.CompletedProcess[str]]:
    env = os.environ.copy()
    env.pop("FIRMABLE_API_KEY", None)
    return [
        subprocess.run(cmd + args, cwd=ROOT, env=env, capture_output=True, text=True, timeout=30)
        for cmd in COMMANDS
    ]


def main() -> None:
    for args, expected in [
        ([], ("Company: Acme", "Decision: yes", "2. POST /decisions ok")),
        (["--max-credits", "0.5"], ("budget_exceeded:", "1. GET /company not_sent")),
    ]:
        python, typescript = run(args)
        for result in (python, typescript):
            assert result.returncode == 0, result.stderr
            assert not result.stderr, result.stderr
            assert all(text in result.stdout for text in expected), result.stdout
        assert python.stdout == typescript.stdout, (python.stdout, typescript.stdout)

    for args, error in [
        (["--live"], "error: --live requires --max-credits"),
        (["--live", "--max-credits", "3"], "error: --live requires FIRMABLE_API_KEY"),
    ]:
        for result in run(args):
            assert result.returncode == 2, result
            assert not result.stdout, result.stdout
            assert result.stderr.strip() == error, result.stderr

    print("Python and TypeScript client examples agree in offline and budget-refusal modes.")


if __name__ == "__main__":
    main()
