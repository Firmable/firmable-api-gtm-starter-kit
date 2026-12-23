"""Unit tests for .github/scripts/check_layout.py."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_layout.py")
FOLDERS = ("gtm", "decisions", "tech-intelligence", "ai-adoption")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _build_valid_tree(root: Path) -> None:
    for folder in FOLDERS:
        name = "sample-recipe"
        mod = "sample_recipe"
        script_name = f"{folder}-{name}"
        rdir = root / folder / "recipes" / name
        _write(rdir / "README.md", "# Sample\n")
        _write(rdir / "config.example.json", "{}\n")
        _write(rdir / "curl/requests.sh", "#!/usr/bin/env bash\n")
        _write(rdir / "examples/input.csv", "domain\nacme.example\n")
        _write(rdir / "python/README.md", "# Python\n")
        _write(
            rdir / "python/pyproject.toml",
            f'[project]\nname = "{script_name}"\n[project.scripts]\n{script_name} = "{mod}.cli:main"\n',
        )
        _write(rdir / f"python/src/{mod}/__init__.py", "")
        _write(rdir / f"python/src/{mod}/cli.py", "")
        _write(rdir / f"python/src/{mod}/recipe.py", "")
        _write(rdir / "python/tests/test_sample.py", "")
        _write(rdir / "typescript/README.md", "# TS\n")
        _write(
            rdir / "typescript/package.json",
            json.dumps({"name": script_name, "bin": {script_name: "dist/src/cli.js"}}),
        )
        _write(rdir / "typescript/tsconfig.json", "{}\n")
        _write(rdir / "typescript/src/cli.ts", "")
        _write(rdir / "typescript/src/recipe.ts", "")
        _write(rdir / "typescript/tests/sample.test.ts", "")
        (root / folder / "tests/fixtures" / name).mkdir(parents=True, exist_ok=True)
        _write(root / folder / "requirements-dev.txt", f"pytest>=8\n-e shared/python\n-e recipes/{name}/python\n")
        _write(
            root / folder / "tsconfig.json",
            json.dumps({"files": [], "references": [{"path": f"recipes/{name}/typescript"}]}),
        )
        _write(root / folder / "README.md", f"| [{name}](recipes/{name}) |\n")

    _write(
        root / "README.md",
        '\n'.join([
            '<img src="assets/banner.png" alt="Starter kit: 4 recipes">',
            "| [gtm](gtm) | 1 | gtm | api |",
            "| [decisions](decisions) | 1 | decisions | api |",
            "| [tech-intelligence](tech-intelligence) | 1 | tech | api |",
            "| [ai-adoption](ai-adoption) | 1 | ai | api |",
            "├── gtm/                    1 recipes",
            "├── decisions/              1 recipes",
            "├── tech-intelligence/      1 recipes",
            "├── ai-adoption/            1 recipes",
        ]) + "\n",
    )


def _run_check(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), "--root", str(root)],
        capture_output=True,
        text=True,
    )


class CheckLayoutTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="check-layout-"))
        _build_valid_tree(self.tmp)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_valid_tree_passes(self) -> None:
        res = _run_check(self.tmp)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_missing_requirements_entry_fails(self) -> None:
        req = self.tmp / "gtm/requirements-dev.txt"
        req.write_text("pytest>=8\n-e shared/python\n", encoding="utf-8")
        res = _run_check(self.tmp)
        self.assertEqual(res.returncode, 1)
        self.assertIn("gtm/sample-recipe", res.stdout)

    def test_missing_tsconfig_reference_fails(self) -> None:
        tc = self.tmp / "decisions/tsconfig.json"
        tc.write_text(json.dumps({"files": [], "references": []}), encoding="utf-8")
        res = _run_check(self.tmp)
        self.assertEqual(res.returncode, 1)
        self.assertIn("decisions/sample-recipe", res.stdout)

    def test_missing_folder_readme_link_fails(self) -> None:
        rm = self.tmp / "gtm/README.md"
        rm.write_text("# empty\n", encoding="utf-8")
        res = _run_check(self.tmp)
        self.assertEqual(res.returncode, 1)
        self.assertIn("gtm/sample-recipe", res.stdout)

    def test_missing_python_tests_fails(self) -> None:
        (self.tmp / "gtm/recipes/sample-recipe/python/tests").rename(
            self.tmp / "gtm/recipes/sample-recipe/python/tests-moved"
        )
        res = _run_check(self.tmp)
        self.assertEqual(res.returncode, 1)
        self.assertIn("gtm/sample-recipe", res.stdout)

    def test_mismatched_console_script_and_bin_fails(self) -> None:
        pp = self.tmp / "ai-adoption/recipes/sample-recipe/python/pyproject.toml"
        pp.write_text(
            '[project]\nname = "wrong"\n[project.scripts]\nwrong-name = "sample_recipe.cli:main"\n',
            encoding="utf-8",
        )
        res = _run_check(self.tmp)
        self.assertEqual(res.returncode, 1)
        self.assertIn("ai-adoption/sample-recipe", res.stdout)

    def test_missing_fixture_folder_fails(self) -> None:
        shutil.rmtree(self.tmp / "tech-intelligence/tests/fixtures/sample-recipe")
        res = _run_check(self.tmp)
        self.assertEqual(res.returncode, 1)
        self.assertIn("tech-intelligence/sample-recipe", res.stdout)

    def test_wrong_root_banner_count_fails(self) -> None:
        rm = self.tmp / "README.md"
        rm.write_text(rm.read_text(encoding="utf-8").replace("4 recipes", "99 recipes"), encoding="utf-8")
        res = _run_check(self.tmp)
        self.assertEqual(res.returncode, 1)
        self.assertIn("banner alt text", res.stdout)

    def test_wrong_root_table_and_tree_counts_fail(self) -> None:
        rm = self.tmp / "README.md"
        txt = rm.read_text(encoding="utf-8")
        txt = txt.replace("| [gtm](gtm) | 1 |", "| [gtm](gtm) | 9 |")
        txt = txt.replace("├── gtm/                    1 recipes", "├── gtm/                    9 recipes")
        rm.write_text(txt, encoding="utf-8")
        res = _run_check(self.tmp)
        self.assertEqual(res.returncode, 1)
        self.assertIn("Folders table", res.stdout)
        self.assertIn("layout tree", res.stdout)


if __name__ == "__main__":
    unittest.main()
