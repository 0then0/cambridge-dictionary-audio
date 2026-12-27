"""Regression cases for selective CI and the release matrix."""

import pytest

from scripts.ci_changes import changed_suites, matrix, suites


@pytest.mark.parametrize(
    ("paths", "expected"),
    [
        (["docs/collection.md", "README.md", "extension/README.md"], set()),
        (["cambridge_audio/anki.py", "tests/core/test_mobile_contract.py"], {"python"}),
        (["extension/src/main.ts"], {"extension"}),
        (["assets/icon.svg", "pyproject.toml"], {"python", "extension"}),
        (["mobile/androidApp/build.gradle.kts"], {"android"}),
        (["mobile/iosApp/CambridgeAudio/Locales.swift"], {"ios"}),
        (["mobile/shared/src/commonMain/Export.kt"], {"android", "ios"}),
        (["contracts/anki.json"], {"python", "android", "ios"}),
        (["mobile/native/audio.c"], {"android", "ios"}),
        (["mobile/androidApp/a.kt", "extension/package.json"], {"android", "extension"}),
        ([".github/workflows/checks.yml"], {"python", "extension", "android", "ios"}),
    ],
)
def test_changed_paths_select_consumers(paths, expected):
    assert suites(paths) == expected


def test_unknown_base_never_skips_checks():
    assert changed_suites("") == {"python", "extension", "android", "ios"}


@pytest.mark.parametrize("gui", [False, True])
def test_fast_matrix_omits_only_older_macos(gui):
    def combinations(full):
        return {(job["os"], job["python"]) for job in matrix(gui=gui, full=full)}

    fast, full = combinations(False), combinations(True)
    assert len(full) == (7 if gui else 9)
    assert ("macos-latest", "3.15") in fast
    assert fast == full - {("macos-latest", "3.11")}
