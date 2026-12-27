"""Select GitHub Actions jobs from the complete diff, including deleted paths."""

import json
import subprocess
import sys

SUITES = {"python", "extension", "android", "ios"}
SHARED = {".editorconfig", "LICENSE", "LICENSE-MIT", "NOTICE", "scripts/ci_changes.py"}


def suites(paths):
    selected = set()
    for path in paths:
        if path.endswith(".md") or path.startswith("docs/"):
            continue
        if path in SHARED or path.startswith(".github/workflows/"):
            return SUITES
        if path.startswith("extension/"):
            selected.add("extension")
            continue
        if path in {"pyproject.toml", "assets/icon.svg", "scripts/package_extension.py"}:
            selected.add("extension")
        if path.startswith("mobile/androidApp/"):
            selected.add("android")
        elif path.startswith("mobile/iosApp/") or path in {
            "mobile/.swift-format",
            "mobile/swift-format.resolved",
            "scripts/build_mobile_apple.sh",
            "scripts/sign_mobile_ios.py",
        }:
            selected.add("ios")
        elif (
            path.startswith(("mobile/", "contracts/"))
            or path == "packaging/ffmpeg-sources.json"
            or (path.startswith("scripts/") and "mobile" in path)
        ):
            selected.update(("android", "ios"))
        if not path.startswith("mobile/") or path.startswith("mobile/locales/"):
            selected.add("python")
    return selected


def changed_suites(base):
    if not base or not base.strip("0"):
        return SUITES
    # A force push can make the previous SHA unreachable. Fail open to all tests.
    diff = subprocess.run(
        ["git", "diff", "--no-renames", "--name-only", "-z", base, "HEAD", "--"],
        stdout=subprocess.PIPE,
    )
    if diff.returncode:
        return SUITES
    return suites(diff.stdout.decode(errors="replace").split("\0")[:-1])


def matrix(*, gui, full):
    versions = {
        "ubuntu-latest": ["3.11", "3.12", "3.15"] if gui else [f"3.{n}" for n in range(11, 16)],
        "windows-latest": ["3.11", "3.15"],
        "macos-latest": ["3.11", "3.15"] if full else ["3.15"],
    }
    return [{"os": os, "python": v} for os, supported in versions.items() for v in supported]


if __name__ == "__main__":
    full = sys.argv[1] == "--full"
    selected = SUITES if full else changed_suites(sys.argv[1])
    for name in sorted(SUITES):
        print(f"{name}={json.dumps(name in selected)}")
    for name in ("check", "gui"):
        print(f"{name}={json.dumps(matrix(gui=name == 'gui', full=full))}")
