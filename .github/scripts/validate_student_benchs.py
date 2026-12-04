#!/usr/bin/env python3
import os
import subprocess
import sys
from pathlib import Path


def main():
    base_sha = os.environ["BASE_SHA"]
    head_sha = os.environ["HEAD_SHA"]
    changed_paths = subprocess.check_output(
        ["git", "diff", "--name-only", "-z", f"{base_sha}...{head_sha}"]
    ).decode().split("\0")

    studies = {
        parts[1]
        for path in changed_paths
        if path.startswith("students-benchs/")
        for parts in [path.split("/")]
        if len(parts) > 2 and parts[1] != "CONTRIBUTING.md"
    }

    if not studies:
        print("No student benchmark studies changed.")
        return 0

    errors = []
    for study in sorted(studies):
        study_dir = Path("students-benchs") / study
        if not study_dir.is_dir():
            continue

        missing = []
        if not any((study_dir / name).is_file() for name in ("authors", "authors.md")):
            missing.append("authors (or authors.md)")
        if not (study_dir / "poster.pdf").is_file():
            missing.append("poster.pdf")
        dataset_dir = study_dir / "dataset"
        if not dataset_dir.is_dir() or not any(dataset_dir.glob("*.csv")):
            missing.append("dataset/*.csv")

        if missing:
            errors.append(f"{study}: missing {', '.join(missing)}")

    if errors:
        print("Student benchmark submissions must include authors, poster.pdf, and dataset/*.csv:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("All changed student benchmark studies follow the required layout.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
