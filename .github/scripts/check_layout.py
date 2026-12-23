"""Fail if a recipe is missing required files, registrations, or matching README counts.

Standard library only (Python 3.11+). Contains no URLs so check_hosts.py stays green.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

FOLDERS = ("gtm", "decisions", "tech-intelligence", "ai-adoption")


def _module_dirs(py_src: Path) -> list[Path]:
    if not py_src.is_dir():
        return []
    return sorted(
        p for p in py_src.iterdir()
        if p.is_dir() and not p.name.startswith(".") and p.name != "__pycache__" and not p.name.endswith(".egg-info")
    )


def _check_folder(root: Path, folder: str, problems: list[str]) -> int:
    fdir = root / folder
    recipes_dir = fdir / "recipes"
    if not recipes_dir.is_dir():
        problems.append(f"{folder}: missing recipes/ directory")
        return 0

    dirs = sorted(p.name for p in recipes_dir.iterdir() if p.is_dir() and not p.name.startswith("."))
    dir_set = set(dirs)

    req_file = fdir / "requirements-dev.txt"
    if not req_file.is_file():
        problems.append(f"{folder}: missing requirements-dev.txt")
    else:
        req_text = req_file.read_text(encoding="utf-8")
        req_recipes = set(re.findall(r"^-e\s+recipes/([^/\s]+)/python\s*$", req_text, flags=re.MULTILINE))
        for name in sorted(dir_set - req_recipes):
            problems.append(f"{folder}/{name}: missing -e recipes/{name}/python in requirements-dev.txt")
        for name in sorted(req_recipes - dir_set):
            problems.append(f"{folder}/{name}: listed in requirements-dev.txt but recipes/{name}/ does not exist")

    tsconfig_file = fdir / "tsconfig.json"
    if not tsconfig_file.is_file():
        problems.append(f"{folder}: missing tsconfig.json")
    else:
        tsconfig = json.loads(tsconfig_file.read_text(encoding="utf-8"))
        refs = tsconfig.get("references", [])
        ts_recipes: set[str] = set()
        for ref in refs:
            m = re.fullmatch(r"recipes/([^/]+)/typescript", ref.get("path", ""))
            if m:
                ts_recipes.add(m.group(1))
        for name in sorted(dir_set - ts_recipes):
            problems.append(f"{folder}/{name}: missing reference recipes/{name}/typescript in tsconfig.json")
        for name in sorted(ts_recipes - dir_set):
            problems.append(f"{folder}/{name}: listed in tsconfig.json but recipes/{name}/ does not exist")

    readme_file = fdir / "README.md"
    if not readme_file.is_file():
        problems.append(f"{folder}: missing README.md")
    else:
        readme_text = readme_file.read_text(encoding="utf-8")
        linked = set(re.findall(r"\(recipes/([^)/]+)\)", readme_text))
        for name in sorted(dir_set - linked):
            problems.append(f"{folder}/{name}: missing link (recipes/{name}) in {folder}/README.md")
        for name in sorted(linked - dir_set):
            problems.append(f"{folder}/{name}: linked in {folder}/README.md but recipes/{name}/ does not exist")

    for name in dirs:
        rdir = recipes_dir / name
        required_files = (
            "README.md",
            "config.example.json",
            "curl/requests.sh",
            "python/README.md",
            "python/pyproject.toml",
            "typescript/README.md",
            "typescript/package.json",
            "typescript/tsconfig.json",
            "typescript/src/cli.ts",
            "typescript/src/recipe.ts",
        )
        for rel in required_files:
            if not (rdir / rel).is_file():
                problems.append(f"{folder}/{name}: missing {rel}")

        if not (rdir / "examples/input.csv").is_file() and not (rdir / "examples/input.json").is_file():
            problems.append(f"{folder}/{name}: missing examples/input.csv or examples/input.json")

        mod_dirs = _module_dirs(rdir / "python/src")
        if len(mod_dirs) != 1:
            problems.append(f"{folder}/{name}: expected exactly one module directory under python/src/, found {len(mod_dirs)}")
        else:
            mod = mod_dirs[0]
            for py_file in ("__init__.py", "cli.py", "recipe.py"):
                if not (mod / py_file).is_file():
                    problems.append(f"{folder}/{name}: missing python/src/{mod.name}/{py_file}")

        py_tests_dir = rdir / "python/tests"
        if not py_tests_dir.is_dir() or not any(py_tests_dir.glob("test_*.py")):
            problems.append(f"{folder}/{name}: missing python/tests/test_*.py")

        ts_tests_dir = rdir / "typescript/tests"
        if not ts_tests_dir.is_dir() or not any(ts_tests_dir.glob("*.test.ts")):
            problems.append(f"{folder}/{name}: missing typescript/tests/*.test.ts")

        if not (fdir / "tests/fixtures" / name).is_dir():
            problems.append(f"{folder}/{name}: missing tests/fixtures/{name}/")

        pyproject_file = rdir / "python/pyproject.toml"
        package_file = rdir / "typescript/package.json"
        if pyproject_file.is_file() and package_file.is_file():
            pyproject = tomllib.loads(pyproject_file.read_text(encoding="utf-8"))
            scripts = list(pyproject.get("project", {}).get("scripts", {}).keys())
            pkg = json.loads(package_file.read_text(encoding="utf-8"))
            bin_field = pkg.get("bin", {})
            bins = list(bin_field.keys()) if isinstance(bin_field, dict) else []
            if len(scripts) != 1 or len(bins) != 1 or scripts[0] != bins[0]:
                problems.append(
                    f"{folder}/{name}: console script {scripts} in pyproject.toml does not match bin {bins} in package.json"
                )

    return len(dirs)


def _check_root_readme(root: Path, counts: dict[str, int], problems: list[str]) -> None:
    readme_file = root / "README.md"
    if not readme_file.is_file():
        problems.append("README.md: missing root README.md")
        return

    text = readme_file.read_text(encoding="utf-8")
    total = sum(counts.values())

    banner_m = re.search(r'alt="[^"]*?(\d+)\s+recipes"', text)
    if not banner_m:
        problems.append("README.md: banner alt text recipe count not found")
    elif int(banner_m.group(1)) != total:
        problems.append(f"README.md: banner alt text says {banner_m.group(1)} recipes, expected {total}")

    for folder, expected in counts.items():
        row_m = re.search(rf"^\|\s*\[{re.escape(folder)}\]\({re.escape(folder)}\)\s*\|\s*(\d+)\s*\|", text, flags=re.MULTILINE)
        if not row_m:
            problems.append(f"README.md: Folders table row for {folder} not found")
        elif int(row_m.group(1)) != expected:
            problems.append(f"README.md: Folders table lists {row_m.group(1)} recipes for {folder}, expected {expected}")

        tree_m = re.search(rf"^[├└]──\s*{re.escape(folder)}/\s+(\d+)\s+recipes\b", text, flags=re.MULTILINE)
        if not tree_m:
            problems.append(f"README.md: layout tree count for {folder}/ not found")
        elif int(tree_m.group(1)) != expected:
            problems.append(f"README.md: layout tree lists {tree_m.group(1)} recipes for {folder}/, expected {expected}")


def check_layout(root: Path) -> list[str]:
    problems: list[str] = []
    counts: dict[str, int] = {}
    for folder in FOLDERS:
        counts[folder] = _check_folder(root, folder, problems)
    _check_root_readme(root, counts, problems)
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check starter kit recipe layout and registrations.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Repository root directory")
    args = parser.parse_args(argv)
    problems = check_layout(args.root)
    if problems:
        for problem in problems:
            print(problem)
        return 1
    print("Repository layout and registrations are consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
