"""Use the desktop entry point with a native Anki export and mocked Cambridge HTTP."""

import os
from threading import Event
from unittest.mock import Mock

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6", reason="Install the gui group to run desktop tests")

from PySide6.QtWidgets import QFileDialog  # noqa: E402

from cambridge_audio.dictionary import dictionary_url  # noqa: E402
from cambridge_audio.gui import workers  # noqa: E402
from cambridge_audio.library import save_metadata, scan_recordings  # noqa: E402
from cambridge_audio.service import Recording  # noqa: E402
from tests.core.test_batch import LEAD, router  # noqa: E402
from tests.gui.helpers import wait_until  # noqa: E402
from tests.gui.test_anki_text import ANKI_EXPORT, read_updates  # noqa: E402


def open_export(window, monkeypatch):
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: (str(ANKI_EXPORT), ""))
    window.anki_notes_button.click()
    dialog = window._anki_notes_dialog
    assert dialog.isVisible() and dialog.isModal()
    assert not dialog.search_button.isEnabled() and not dialog.export_button.isEnabled()
    dialog.word_combo.setCurrentIndex(1)
    dialog.audio_combo.setCurrentIndex(1)
    assert not dialog.search_button.isEnabled()
    dialog.audio_combo.setCurrentIndex(3)
    assert dialog.search_button.isEnabled()
    return dialog


def choose_recording(dialog, note_index, definition, ipa):
    dialog.table.setCurrentCell(note_index, 0)
    assert dialog.recording_combo.currentData() is None
    for index in range(1, dialog.recording_combo.count()):
        choice = dialog.recording_combo.itemData(index)
        if choice.entry.definition == definition and choice.pronunciation.ipa == ipa:
            dialog.recording_combo.setCurrentIndex(index)
            dialog.recording_combo.activated.emit(index)
            return choice
    raise AssertionError((definition, ipa))


def test_preview_and_export_require_a_separate_choice_per_guid(
    app, window, tmp_path, monkeypatch, client
):
    lead = dictionary_url("lead")
    calls = router(client, {lead: LEAD})
    monkeypatch.setattr(workers, "CambridgeClient", lambda **kwargs: client)
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *args: str(tmp_path))
    window.accent = "uk"
    dialog = open_export(window, monkeypatch)
    dialog.search_button.click()
    wait_until(app, lambda: dialog._worker is None)

    def status(index):
        return dialog.table.item(index, 3).text()

    assert calls == [lead, dictionary_url("good morning")]
    assert "Audio field already filled" in status(2)
    assert "No result" in status(3)
    assert "No recording for the selected pronunciation" in status(0)
    assert not dialog.export_button.isEnabled()

    dialog.accent_combo.setCurrentIndex(dialog.accent_combo.findData("us"))
    assert "Choose a pronunciation" in status(0) and "Choose a pronunciation" in status(1)
    assert not dialog.export_button.isEnabled()
    metal = choose_recording(dialog, 0, "a metal", "led")
    assert status(0) == "Will update" and "Choose a pronunciation" in status(1)
    assert "diagram.png" in dialog.fields_text.toPlainText()
    verb = choose_recording(dialog, 1, "to guide", "lid")
    assert status(1) == "Will update"

    dialog.export_button.click()
    wait_until(app, lambda: dialog._worker is None)
    output = next(tmp_path.glob("cambridge-anki-update-*/updates.tsv"))
    assert calls[2:] == [metal.pronunciation.url, verb.pronunciation.url]
    assert [row[1] for row in read_updates(output)[1]] == [
        dialog.table.item(0, 1).text(),
        dialog.table.item(1, 1).text(),
    ]
    assert "IMPORT.txt" in dialog.status_label.text()
    assert dialog.open_button.isVisible()
    assert not scan_recordings(window.output_dir)
    dialog.reject()
    assert window._anki_notes_dialog is None


def test_export_scans_saved_audio_once_and_downloads_a_missing_record(
    app, window, tmp_path, monkeypatch, client, mp3
):
    calls = router(client, {dictionary_url("lead"): LEAD})
    monkeypatch.setattr(workers, "CambridgeClient", lambda **kwargs: client)
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *args: str(tmp_path))
    scans = Mock(wraps=scan_recordings)
    monkeypatch.setattr(workers, "scan_recordings", scans)
    window.accent = "us"
    dialog = open_export(window, monkeypatch)
    dialog.search_button.click()
    wait_until(app, lambda: dialog._worker is None)
    metal = choose_recording(dialog, 0, "a metal", "led")
    verb = choose_recording(dialog, 1, "to guide", "lid")
    recording = window.output_dir / "lead.us.mp3"
    recording.parent.mkdir(exist_ok=True)
    recording.write_bytes(mp3)
    save_metadata(Recording("lead", "us", recording, "led", "", audio_url=metal.pronunciation.url))

    dialog.export_button.click()
    wait_until(app, lambda: dialog._worker is None)
    scans.assert_called_once_with(window.output_dir)
    assert [url for url in calls if url.endswith(".mp3")] == [verb.pronunciation.url]
    output = next(tmp_path.glob("cambridge-anki-update-*/updates.tsv"))
    first_audio = read_updates(output)[1][0][6].removeprefix("[sound:").removesuffix("]")
    assert (output.parent / "media" / first_audio).read_bytes() == mp3
    dialog.reject()


def test_close_waits_for_an_inflight_lookup(app, window, monkeypatch, client):
    entered, release = Event(), Event()
    lead = dictionary_url("lead")
    router(client, {lead: LEAD})
    original = client.session.get.side_effect

    def blocking_request(*args, **kwargs):
        entered.set()
        if not release.wait(5):
            raise TimeoutError("Test did not release the request")
        return original(*args, **kwargs)

    client.session.get.side_effect = blocking_request
    monkeypatch.setattr(workers, "CambridgeClient", lambda **kwargs: client)
    dialog = open_export(window, monkeypatch)
    dialog.search_button.click()
    try:
        assert entered.wait(3)
        dialog.reject()
        assert dialog.isVisible() and window._anki_notes_dialog is dialog
        assert not dialog.export_button.isEnabled()
    finally:
        release.set()
    wait_until(app, lambda: window._anki_notes_dialog is None)
