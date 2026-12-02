"""Background download, translation and dictionary installation tasks."""

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from ..batch import SaveSettings
from ..batch import lookup as batch_lookup
from ..batch import save_item as save_batch_item
from ..dictionary import (
    CambridgeClient,
    SelectionRequired,
)
from ..errors import diagnostic_details
from ..i18n import translate
from ..library import (
    SavedRecording,
    read_recording,
    read_valid_audio,
    save_metadata,
    scan_recordings,
)
from ..service import DownloadCancelled, Recording, download_recordings, preview_recording
from ..translations import (
    persist_translation,
    resolve_translation,
)
from ..wikdict import (
    install_dictionary,
)
from .anki_text import export_anki_updates


@dataclass(frozen=True)
class DownloadRequest:
    word: str
    output_dir: Path
    accent: str
    language: str
    translation: bool = False
    combine: bool = False
    overwrite: bool = False
    variant_id: str | None = None
    entries: tuple | None = None
    target: Recording | None = None
    translation_language: str = "russian"
    dictionary_dir: Path | None = None
    select_only: bool = False
    preview_choice: object = None
    preview_dir: Path | None = None
    sense_id: str | None = None
    prepared_translation: object = None


class DownloadWorker(QThread):
    recording = Signal(object)
    completed = Signal(object)
    failed = Signal(str)
    selection = Signal(object)
    previewed = Signal(object)

    def __init__(self, request: DownloadRequest, parent=None):
        super().__init__(parent)
        self.request = request
        self.metadata_error = ""

    def _save_metadata(self, record, translations=()):
        try:
            save_metadata(
                record,
                translations,
                self.request.translation_language if self.request.translation else None,
            )
        except OSError as exc:
            self.metadata_error = diagnostic_details(exc)

    def _recording_saved(self, record):
        self._save_metadata(record)
        self.recording.emit(record)

    def _check_cancelled(self):
        if self.isInterruptionRequested():
            raise DownloadCancelled(translate("Download cancelled.", self.request.language))

    def run(self):
        request = self.request
        try:
            with CambridgeClient(
                language=request.language, check_cancelled=self._check_cancelled
            ) as client:
                if request.preview_choice is not None:
                    path = preview_recording(
                        client,
                        request.preview_choice,
                        request.preview_dir,
                        collection_dir=request.output_dir,
                    )
                    self.previewed.emit(path)
                    return
                result = download_recordings(
                    client,
                    request.word,
                    request.output_dir,
                    request.accent,
                    overwrite=request.overwrite,
                    combine=request.combine,
                    translation=request.translation_language if request.translation else None,
                    variant_id=request.variant_id,
                    sense_id=request.sense_id,
                    entries=request.entries,
                    target=request.target,
                    dictionary_dir=request.dictionary_dir,
                    on_recording=self._recording_saved,
                    check_cancelled=self._check_cancelled,
                    select_only=request.select_only,
                    audio_cache_dir=request.preview_dir,
                    prepared_translation=request.prepared_translation,
                )
            for record in result.recordings:
                self._save_metadata(
                    record, () if result.translation_results else result.translations
                )
            for record, translation in zip(
                result.recordings, result.translation_results, strict=False
            ):
                persist_translation(read_recording(record.reference), translation)
            self.completed.emit(result)
        except SelectionRequired as exc:
            self.selection.emit(exc)
        except Exception as exc:
            # Keep the UI usable even when a dependency raises an unexpected error.
            self.failed.emit(diagnostic_details(exc))


class BatchLookupWorker(QThread):
    """Search batch queries one by one; emits plain data only, never touches widgets."""

    searching = Signal(int, str)
    looked_up = Signal(int, str, str, object, str)

    def __init__(self, generation: int, queries: tuple, language: str, parent=None):
        super().__init__(parent)
        self.generation = generation
        self.queries = tuple(queries)  # normalized, unique queries
        self.language = language

    def _check_cancelled(self):
        if self.isInterruptionRequested():
            raise DownloadCancelled(translate("Download cancelled.", self.language))

    def run(self):
        try:
            # One client: the process-wide pacer and HTTP 429 handling stay in force.
            with CambridgeClient(
                language=self.language, check_cancelled=self._check_cancelled
            ) as client:
                for query in self.queries:
                    self._check_cancelled()
                    self.searching.emit(self.generation, query)
                    status, entries, details = batch_lookup(client, query)
                    self.looked_up.emit(self.generation, query, status, entries, details)
        except DownloadCancelled:
            pass


class BatchSaveWorker(QThread):
    """Save a frozen plan sequentially through the shared download service."""

    saving = Signal(int, str)
    saved = Signal(int, str, str, str)

    def __init__(self, generation: int, items: tuple, settings: SaveSettings, parent=None):
        super().__init__(parent)
        self.generation = generation
        self.items = tuple(items)
        self.settings = settings

    def _check_cancelled(self):
        if self.isInterruptionRequested():
            raise DownloadCancelled(translate("Download cancelled.", self.settings.language))

    def run(self):
        try:
            with CambridgeClient(
                language=self.settings.language, check_cancelled=self._check_cancelled
            ) as client:
                for item in self.items:
                    self._check_cancelled()
                    self.saving.emit(self.generation, item.key)
                    outcome, details = save_batch_item(
                        client, item, self.settings, check_cancelled=self._check_cancelled
                    )
                    self.saved.emit(self.generation, item.key, outcome, details)
        except DownloadCancelled:
            pass


class AnkiUpdateWorker(QThread):
    completed = Signal(object)
    failed = Signal(str)

    def __init__(
        self, notes, fields, choices, destination, cache_dir, collection_dir, language, parent
    ):
        super().__init__(parent)
        self.notes = notes
        self.fields = fields
        self.choices = choices.copy()
        self.destination = destination
        self.cache_dir = cache_dir
        self.collection_dir = collection_dir
        self.language = language

    def _check_cancelled(self):
        if self.isInterruptionRequested():
            raise DownloadCancelled(translate("Download cancelled.", self.language))

    def run(self):
        try:
            self._check_cancelled()
            stored_audio = defaultdict(list)
            for saved in scan_recordings(self.collection_dir):
                record = saved.recording
                if record.audio_url:
                    stored_audio[record.audio_id].append(record)
            with CambridgeClient(
                language=self.language, check_cancelled=self._check_cancelled
            ) as client:

                def prepare_audio(choice):
                    for record in stored_audio.get(choice.pronunciation.id, ()):
                        if (content := read_valid_audio(record)) is not None:
                            return content
                    return preview_recording(client, choice, self.cache_dir).read_bytes()

                output = export_anki_updates(
                    self.notes,
                    *self.fields,
                    self.choices,
                    self.destination,
                    prepare_audio,
                    check_cancelled=self._check_cancelled,
                    language=self.language,
                )
            self.completed.emit(output)
        except DownloadCancelled:
            pass
        except Exception as exc:
            self.failed.emit(diagnostic_details(exc))


class TranslationWorker(QThread):
    completed = Signal(object, object, str)

    def __init__(self, saved: SavedRecording, language: str, parent=None):
        super().__init__(parent)
        self.saved = saved
        self.language = language
        self.target_language = parent.translation_language if parent else "russian"
        self.dictionary_dir = parent.dictionary_dir if parent else None

    def _check_cancelled(self):
        if self.isInterruptionRequested():
            raise DownloadCancelled(translate("Download cancelled.", self.language))

    def run(self):
        try:
            with CambridgeClient(
                language=self.language, check_cancelled=self._check_cancelled
            ) as client:
                result = resolve_translation(
                    client, self.saved, self.target_language, directory=self.dictionary_dir
                )
            self.completed.emit(self.saved, result, "")
        except Exception as exc:
            self.completed.emit(self.saved, (), diagnostic_details(exc))


class DictionaryWorker(QThread):
    completed = Signal(str)
    failed = Signal(str)
    progress = Signal(int, int)

    def __init__(self, directory, parent=None):
        super().__init__(parent)
        self.directory = directory

    def run(self):
        try:

            def cancelled():
                if self.isInterruptionRequested():
                    raise DownloadCancelled("Dictionary installation cancelled.")

            path = install_dictionary(
                self.directory, progress=self.progress.emit, check_cancelled=cancelled
            )
            self.completed.emit(str(path))
        except Exception as exc:
            self.failed.emit(diagnostic_details(exc))
