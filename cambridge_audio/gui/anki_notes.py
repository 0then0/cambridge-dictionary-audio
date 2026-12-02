"""Review Cambridge pronunciations for notes in an Anki text export."""

from html import escape

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from ..batch import ERROR, FOUND, MISSING, SEARCHING
from ..dictionary import variants
from ..errors import friendly_error
from ..i18n import translate
from .anki_text import note_text
from .theme import ComboBox, install_scrollbars
from .workers import AnkiUpdateWorker, BatchLookupWorker, DownloadRequest, DownloadWorker


class AnkiNotesDialog(QDialog):
    def __init__(self, parent, notes, source, *, language, accent, collection_dir, cache_dir, play):
        super().__init__(parent)
        self.setModal(True)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.notes = notes
        self.source = source
        self.language = language
        self._collection_dir = collection_dir
        self._cache_dir = cache_dir
        self._play = play
        self._worker = None
        self._close_result = None
        self._cancelled = False
        self._searching_query = None
        self._output = None
        self._preview = ()
        self._queries = {}
        self._results = {}
        self._choices = {}
        self._build_ui(accent)
        self._mapping_changed()
        available = self.screen().availableGeometry()
        self.resize(min(900, available.width() - 40), min(710, available.height() - 64))

    def _t(self, message, **values):
        return translate(message, self.language, **values)

    def _build_ui(self, accent):
        self.setWindowTitle(self._t("Add audio to Anki notes"))
        layout = QVBoxLayout(self)
        source_label = QLabel(self.source.name)
        source_label.setTextFormat(Qt.TextFormat.PlainText)
        source_label.setWordWrap(True)
        source_label.setToolTip(f"<p>{escape(str(self.source))}</p>")
        layout.addWidget(source_label)

        form = QFormLayout()
        self.word_combo = ComboBox()
        self.audio_combo = ComboBox()
        for combo in (self.word_combo, self.audio_combo):
            combo.addItem(self._t("Choose..."), None)
            combo.setSizeAdjustPolicy(
                ComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
            )
        for number, column in enumerate(self.notes.field_columns, 1):
            name = self._t("Field {number}", number=number)
            sample = next(
                (
                    note.values[column]
                    for note in self.notes.notes
                    if not note.issue and note.values[column]
                ),
                "",
            )
            sample = note_text(sample)
            if sample:
                name += f" · {sample[:55]}" + ("…" if len(sample) > 55 else "")
            self.word_combo.addItem(name, column)
            self.audio_combo.addItem(name, column)
        self.accent_combo = ComboBox()
        for region, label in (("us", "American (US)"), ("uk", "British (UK)"), ("both", "Both")):
            self.accent_combo.addItem(self._t(label), region)
        self.accent_combo.setCurrentIndex(max(0, self.accent_combo.findData(accent)))
        form.addRow(self._t("Word or phrase"), self.word_combo)
        form.addRow(self._t("Audio field"), self.audio_combo)
        form.addRow(self._t("Pronunciation"), self.accent_combo)
        layout.addLayout(form)

        search_controls = QHBoxLayout()
        self.search_button = QPushButton(self._t("Search"))
        self.cancel_button = QPushButton(self._t("Cancel"))
        search_controls.addWidget(self.search_button)
        search_controls.addWidget(self.cancel_button)
        search_controls.addStretch()
        layout.addLayout(search_controls)

        self.table = QTableWidget(len(self.notes.notes), 4)
        self.table.setHorizontalHeaderLabels(
            [self._t("Line"), "GUID", self._t("Word or phrase"), self._t("Status")]
        )
        self.table.verticalHeader().hide()
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setWordWrap(False)
        header = self.table.horizontalHeader()
        for column in (0, 1):
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        for column in (2, 3):
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Stretch)
        for index, note in enumerate(self.notes.notes):
            for column, value in enumerate((str(note.line), note.values[0][:20], "", "")):
                self.table.setItem(index, column, QTableWidgetItem(value))
        install_scrollbars(self.table)
        layout.addWidget(self.table, 1)

        self.fields_text = QPlainTextEdit()
        self.fields_text.setReadOnly(True)
        self.fields_text.setAccessibleName(self._t("Note fields"))
        self.fields_text.setMaximumHeight(96)
        install_scrollbars(self.fields_text)
        layout.addWidget(self.fields_text)
        recording_controls = QHBoxLayout()
        self.recording_combo = ComboBox()
        self.recording_combo.setSizeAdjustPolicy(
            ComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        self.recording_combo.setAccessibleName(self._t("Choose a pronunciation"))
        self.play_button = QPushButton(self._t("Play"))
        recording_controls.addWidget(self.recording_combo, 1)
        recording_controls.addWidget(self.play_button)
        layout.addLayout(recording_controls)

        self.summary_label = QLabel()
        self.status_label = QLabel()
        for label in (self.summary_label, self.status_label):
            label.setWordWrap(True)
            label.setTextFormat(Qt.TextFormat.PlainText)
            layout.addWidget(label)
        self.status_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        actions = QHBoxLayout()
        self.open_button = QPushButton(self._t("Open folder"))
        self.export_button = QPushButton(self._t("Export"))
        self.export_button.setObjectName("downloadButton")
        close_button = QPushButton(self._t("Close"))
        actions.addStretch()
        actions.addWidget(self.open_button)
        actions.addWidget(self.export_button)
        actions.addWidget(close_button)
        layout.addLayout(actions)
        self.table.setCurrentCell(0, 0)

        self.word_combo.currentIndexChanged.connect(self._mapping_changed)
        self.audio_combo.currentIndexChanged.connect(self._mapping_changed)
        self.accent_combo.currentIndexChanged.connect(self._mapping_changed)
        self.table.currentCellChanged.connect(self._show_note)
        self.recording_combo.activated.connect(self._choose_recording)
        self.search_button.clicked.connect(self._search)
        self.cancel_button.clicked.connect(self._cancel)
        self.play_button.clicked.connect(self._preview_audio)
        self.open_button.clicked.connect(self._open_output)
        self.export_button.clicked.connect(self._export)
        close_button.clicked.connect(self.reject)

    def _fields(self):
        return self.word_combo.currentData(), self.audio_combo.currentData()

    def _mapping_changed(self):
        self._preview = ()
        self._queries.clear()
        self._choices.clear()
        word, audio = self._fields()
        if word is not None and audio is not None and word != audio:
            self._preview = self.notes.preview(word, audio, self.language)
            for index, row in enumerate(self._preview):
                if row.query:
                    self._queries.setdefault(row.query, []).append(index)
            for query in self._queries:
                self._autoselect(query)
        if self._output is None:
            self.status_label.clear()
        for index in range(len(self.notes.notes)):
            self._render_row(index)
        self._show_note()

    def _variants(self, query):
        result = self._results.get(query)
        return variants(result[1], self.accent_combo.currentData()) if result else ()

    def _autoselect(self, query):
        choices = self._variants(query)
        if len(choices) == 1:
            for index in self._queries[query]:
                self._choices[self.notes.notes[index].line] = choices[0]

    def _render_row(self, index):
        note = self.notes.notes[index]
        preview = self._preview[index] if self._preview else None
        word = preview.word if preview else ""
        status = self._row_status(note, preview)
        for column, value in ((2, word), (3, status)):
            item = self.table.item(index, column)
            item.setText(value)
            item.setToolTip(f"<p>{escape(value)}</p>" if value else "")

    def _row_status(self, note, preview):
        issue = preview.issue if preview else note.issue
        if issue:
            return self._t("Skipped: {reason}", reason=issue)
        if preview is None:
            return ""
        if note.line in self._choices:
            return self._t("Will update")
        status, _, details = self._results.get(preview.query, ("", (), ""))
        if status == ERROR:
            reason = self._t("Search failed: {error}", error=friendly_error(details, self.language))
        elif status == MISSING:
            reason = self._t("No result")
        elif status == FOUND:
            reason = self._t(
                "Choose a pronunciation"
                if self._variants(preview.query)
                else "No recording for the selected pronunciation"
            )
        elif status == SEARCHING:
            return self._t("Searching...")
        else:
            return self._t("Waiting")
        return self._t("Skipped: {reason}", reason=reason)

    def _show_note(self):
        index = self.table.currentRow()
        self.recording_combo.clear()
        if index < 0:
            self.fields_text.clear()
            self._update_controls()
            return
        note = self.notes.notes[index]
        self.fields_text.setPlainText(
            "\n\n".join(
                self._t("Field {number}", number=number) + "\n" + note.values[column]
                for number, column in enumerate(self.notes.field_columns, 1)
                if column < len(note.values)
            )
        )
        query = self._preview[index].query if self._preview else ""
        selected = self._choices.get(note.line)
        self.recording_combo.addItem(
            self._t("Skip this note" if selected else "Choose a pronunciation"), None
        )
        for choice in self._variants(query):
            audio, entry = choice.pronunciation, choice.entry
            text = " · ".join(
                part
                for part in (
                    audio.accent.upper(),
                    f"/{audio.ipa}/" if audio.ipa else "",
                    self._t(entry.part_of_speech),
                    entry.definition,
                )
                if part
            )
            self.recording_combo.addItem(text, choice)
            self.recording_combo.setItemData(
                self.recording_combo.count() - 1,
                f"<p>{escape(text)}</p>",
                Qt.ItemDataRole.ToolTipRole,
            )
            if selected == choice:
                self.recording_combo.setCurrentIndex(self.recording_combo.count() - 1)
        self._update_controls()

    def _choose_recording(self):
        index = self.table.currentRow()
        note = self.notes.notes[index]
        choice = self.recording_combo.currentData()
        if choice is None:
            self._choices.pop(note.line, None)
        else:
            self._choices[note.line] = choice
        self._render_row(index)
        self._show_note()

    def _pending(self):
        return tuple(
            query
            for query in self._queries
            if query not in self._results or self._results[query][0] == ERROR
        )

    def _update_controls(self):
        idle = self._worker is None
        for combo in (self.word_combo, self.audio_combo, self.accent_combo):
            combo.setEnabled(idle)
        self.search_button.setEnabled(idle and bool(self._pending()))
        self.cancel_button.setEnabled(not idle and not self._cancelled)
        self.export_button.setEnabled(idle and bool(self._choices))
        self.open_button.setVisible(self._output is not None)
        self.recording_combo.setEnabled(idle and self.recording_combo.count() > 1)
        self.play_button.setEnabled(idle and self.recording_combo.currentData() is not None)
        if not self._preview:
            summary = self._t("Choose two different note fields.")
        else:
            ready = len(self._choices)
            summary = self._t(
                "Will update: {ready} · excluded from export: {skipped}",
                ready=ready,
                skipped=len(self._preview) - ready,
            )
        self.summary_label.setText(summary)

    def _search(self):
        worker = BatchLookupWorker(0, self._pending(), self.language, self)
        worker.searching.connect(self._searching)
        worker.looked_up.connect(self._looked_up)
        self._start(worker, self._t("Searching..."))

    def _searching(self, _generation, query):
        self._searching_query = query
        self._results[query] = (SEARCHING, (), "")
        self._refresh_query(query)

    def _looked_up(self, _generation, query, status, entries, details):
        self._searching_query = None
        self._results[query] = (status, entries, details)
        self._autoselect(query)
        self._refresh_query(query)

    def _refresh_query(self, query):
        indices = self._queries[query]
        for index in indices:
            self._render_row(index)
        if self.table.currentRow() in indices:
            self._show_note()
        else:
            self._update_controls()

    def _preview_audio(self):
        choice = self.recording_combo.currentData()
        query = self._preview[self.table.currentRow()].query
        worker = DownloadWorker(
            DownloadRequest(
                query,
                self._collection_dir,
                choice.pronunciation.accent,
                self.language,
                preview_choice=choice,
                preview_dir=self._cache_dir,
            ),
            self,
        )
        worker.previewed.connect(self._previewed)
        worker.failed.connect(self._failed)
        self._start(worker, self._t("Downloading..."))

    def _previewed(self, path):
        if not self._cancelled:
            self._play(path)

    def _export(self):
        directory = QFileDialog.getExistingDirectory(
            self, self._t("Choose export parent folder"), str(self.source.parent)
        )
        if directory:
            worker = AnkiUpdateWorker(
                self.notes,
                self._fields(),
                self._choices,
                directory,
                self._cache_dir,
                self._collection_dir,
                self.language,
                self,
            )
            worker.completed.connect(self._exported)
            worker.failed.connect(self._failed)
            self._start(worker, self._t("Downloading..."))

    def _exported(self, path):
        self._output = path
        self.status_label.setText(
            self._t("Anki export saved: {path}", path=path)
            + "\n"
            + self._t("See IMPORT.txt to copy the MP3s and update your notes in Anki.")
        )

    def _open_output(self):
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(self._output.parent))):
            self.status_label.setText(self._t("Could not open the folder."))

    def _failed(self, details):
        if not self._cancelled:
            self.status_label.setText(friendly_error(details, self.language))
            escaped_details = "<br>".join(escape(line) for line in details.splitlines())
            self.status_label.setToolTip(f"<p>{escaped_details}</p>")

    def _start(self, worker, status):
        self._worker = worker
        self._cancelled = False
        self.status_label.setText(status)
        self.status_label.setToolTip("")
        worker.finished.connect(self._finished)
        worker.finished.connect(worker.deleteLater)
        self._update_controls()
        worker.start()

    def _finished(self):
        self._worker.wait()
        self._worker = None
        if self._searching_query is not None:
            query = self._searching_query
            self._searching_query = None
            self._results.pop(query)
            self._refresh_query(query)
        if self._close_result is not None:
            super().done(self._close_result)
            return
        if self._cancelled:
            self.status_label.setText(self._t("Cancelled. Finished results are kept."))
        elif self.status_label.text() in (self._t("Searching..."), self._t("Downloading...")):
            self.status_label.clear()
        self._update_controls()

    def _cancel(self):
        self._cancelled = True
        self._worker.requestInterruption()
        self.status_label.setText(self._t("Cancelling after the current request..."))
        self._update_controls()

    def done(self, result):
        if self._worker is not None:
            self._close_result = result
            self._cancel()
        else:
            super().done(result)

    def shutdown(self):
        if self._worker is not None:
            self._worker.requestInterruption()
            self._worker.wait()
