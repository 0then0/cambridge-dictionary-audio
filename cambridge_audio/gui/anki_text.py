"""Read and update Anki's own Notes in Plain Text exports by GUID."""

import csv
import hashlib
import re
import shutil
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from itertools import chain
from os import fstat
from pathlib import Path
from tempfile import mkdtemp

from bs4 import BeautifulSoup

from ..anki import SOURCES
from ..dictionary import BASE_URL, Variant, is_mp3, normalize_word
from ..i18n import translate

# Anki generates GUIDs by encoding random 64-bit numbers with its base-91 alphabet.
GUID = re.compile(r"[A-Za-z0-9!#$%&()*+,./:;<=>?@\[\]^_`{|}~\-]{1,10}")
PREFIX_COLUMNS = ("guid column", "notetype column", "deck column")
HEADER_KEYS = {"separator", "html", "tags column", *PREFIX_COLUMNS}
IMPORT_AUDIO_COLUMN = "CDA: Import audio"
KEEP_VALUE_COLUMN = "CDA: Keep existing value"

IMPORT_INSTRUCTIONS = """Update existing Anki notes by GUID
1. In the original Anki profile, copy the MP3 files from media/ directly into
   collection.media. Keep any existing files with the same name and contents.
2. Use File > Import to open updates.tsv directly. Select the original note type
   and deck. Use Tab and Allow HTML, and set Existing notes to Update.
3. Check that Anki uses column 2 as GUID. Under Field Mapping, map note field
   {audio_field} to "{audio_column}". If the first field is a different field,
   map it to "{keep_column}". Set the remaining fields and Tags to Nothing.
   Leave extra import tags empty. Import while the target audio fields are empty.
4. The import summary should report zero added notes. Undo the import if it
   reports additions and check the profile and mappings. Play a card that
   displays the audio field.
   https://docs.ankiweb.net/manual/importing/text-files#guid-column
"""


@dataclass(frozen=True)
class AnkiNote:
    line: int
    values: tuple[str, ...]
    issue: str


@dataclass(frozen=True)
class NotePreview:
    word: str
    query: str = ""
    issue: str = ""


@dataclass(frozen=True)
class AnkiNotes:
    notes: tuple[AnkiNote, ...]
    field_columns: tuple[int, ...]
    metadata: tuple[tuple[str, int], ...]

    def check_fields(self, word_column: int, audio_column: int, language: str) -> None:
        if (
            word_column == audio_column
            or word_column not in self.field_columns
            or audio_column not in self.field_columns
        ):
            raise ValueError(translate("Choose two different note fields.", language))

    def preview(
        self, word_column: int, audio_column: int, language: str
    ) -> tuple[NotePreview, ...]:
        self.check_fields(word_column, audio_column, language)
        return tuple(
            _preview_note(note, word_column, audio_column, language) for note in self.notes
        )


def note_text(value: str) -> str:
    """Extract search text from an Anki field while leaving the export value intact."""
    if "<" in value or "&" in value:
        fragment = BeautifulSoup(value, "html.parser")
        for tag in fragment.find_all(("br", "div", "p")):
            tag.insert_after(" ")
        value = fragment.get_text()
    return " ".join(value.split())


def _preview_note(note, word_column, audio_column, language):
    word = note_text(note.values[word_column]) if word_column < len(note.values) else ""
    issue = note.issue
    if issue:
        return NotePreview(word, issue=issue)
    if note.values[audio_column] != "":
        return NotePreview(word, issue=translate("Audio field already filled", language))
    try:
        return NotePreview(word, normalize_word(word, language))
    except ValueError as exc:
        return NotePreview(word, issue=str(exc))


def read_anki_notes(path: Path, language: str = "en") -> AnkiNotes:
    """Validate the native header and keep the starting line of each logical TSV record."""
    header = {}
    rows = []
    line_number = 1
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            line = stream.readline()
            while line.startswith("#"):
                key, _, value = line.rstrip("\r\n")[1:].partition(":")
                key = key.strip().lower()
                if key not in HEADER_KEYS or key in header:
                    raise ValueError(translate("Invalid Anki export header.", language))
                header[key] = value
                line_number += 1
                line = stream.readline()
            columns, width = _read_header(header, language)
            reader = csv.reader(chain((line,), stream), delimiter="\t", strict=True)
            data_line = line_number
            # A decoded field fits within the file size. Some Python builds use
            # a 32-bit C long for this setting.
            file_limit = min(fstat(stream.fileno()).st_size, 2**31 - 1)
            previous_limit = csv.field_size_limit(max(csv.field_size_limit(), file_limit))
            try:
                for row in reader:
                    if row:
                        rows.append((line_number, tuple(row)))
                    line_number = data_line + reader.line_num
            finally:
                csv.field_size_limit(previous_limit)
    except (UnicodeError, csv.Error) as exc:
        raise ValueError(
            translate("Invalid UTF-8 or TSV near line {line}.", language, line=line_number)
        ) from exc

    widths = {len(row) for _, row in rows}
    if not widths:
        raise ValueError(translate("The Anki export has no notes.", language))
    if width is None and len(widths) == 1:
        width = next(iter(widths))
    if width is None or width not in widths or width - len(columns) < 2:
        raise ValueError(
            translate("Cannot determine the note fields from this Anki export.", language)
        )
    tags_columns = int("tags column" in columns)
    field_columns = tuple(range(len(columns) - tags_columns, width - tags_columns))
    if "notetype column" in columns:
        index = columns["notetype column"] - 1
        types = {row[index] for _, row in rows if len(row) == width}
        if len(types) != 1 or not next(iter(types)).strip():
            raise ValueError(translate("Export notes of a single type from Anki.", language))

    # Even a malformed record must disqualify another row with the same GUID.
    guids = Counter(row[0] for _, row in rows)
    notes = []
    for line_number, row in rows:
        issue = ""
        if len(row) != width:
            issue = translate("Expected {count} columns", language, count=width)
        elif not GUID.fullmatch(row[0]):
            issue = translate("Invalid GUID", language)
        elif guids[row[0]] > 1:
            issue = translate("Duplicate GUID", language)
        notes.append(AnkiNote(line_number, row, issue))
    return AnkiNotes(tuple(notes), field_columns, tuple(columns.items()))


def _read_header(header, language):
    if "guid column" not in header:
        raise ValueError(
            translate("Export Notes in Plain Text with unique identifiers (GUIDs).", language)
        )
    separator = header.get("separator", "")
    if separator != "\t" and separator.strip().lower() != "tab":
        raise ValueError(translate("Invalid Anki export header.", language))
    if header.get("html", "").strip().lower() != "true":
        raise ValueError(
            translate("Export from Anki with HTML and media references included.", language)
        )
    columns = {}
    for key in (*PREFIX_COLUMNS, "tags column"):
        if key not in header:
            continue
        value = header[key].strip()
        if not re.fullmatch(r"[1-9][0-9]{0,8}", value):
            raise ValueError(translate("Invalid Anki export header.", language))
        index = int(value)
        if (key == "tags column" and index <= len(columns)) or (
            key != "tags column" and index != len(columns) + 1
        ):
            raise ValueError(translate("Invalid Anki export header.", language))
        columns[key] = index
    return columns, columns.get("tags column")


def _write_update_header(stream, notes: AnkiNotes, audio_column: int) -> None:
    metadata_labels = {
        "guid column": "CDA: GUID",
        "notetype column": "CDA: Exported note type",
        "deck column": "CDA: Exported deck",
        "tags column": "CDA: Exported tags",
    }
    labels = [""] * (1 + len(notes.field_columns) + len(notes.metadata))
    labels[0] = "CDA: Mapping required"
    for key, index in notes.metadata:
        labels[index] = metadata_labels[key]
    for number, index in enumerate(notes.field_columns, 1):
        labels[index + 1] = f"CDA: Exported field {number}"
    labels[audio_column + 1] = IMPORT_AUDIO_COLUMN
    labels.append(KEEP_VALUE_COLUMN)
    # Colons prevent Anki from auto-mapping these labels to note fields. Its
    # default first-field column is blank. The final column has a label but no
    # cell in any record, so mapping it preserves the current field or tags.
    stream.write(
        "#separator:tab\n#html:true\n#if matches:update current\n#guid column:2\n"
        f"#tags column:{len(labels)}\n#columns:" + "\t".join(labels) + "\n"
    )


def export_anki_updates(
    notes: AnkiNotes,
    word_column: int,
    audio_column: int,
    choices: dict[int, Variant],
    parent: Path,
    prepare_audio: Callable[[Variant], bytes],
    *,
    check_cancelled: Callable[[], None] = lambda: None,
    language: str = "en",
) -> Path:
    """Write confirmed notes and their MP3s to a fresh folder, publishing the TSV last."""
    preview = notes.preview(word_column, audio_column, language)
    selected = [
        (note, choices[note.line])
        for note, row in zip(notes.notes, preview, strict=True)
        if row.query and note.line in choices
    ]
    if not selected or len(selected) != len(choices):
        raise ValueError("Anki export requires a pronunciation for each selected, eligible row.")

    check_cancelled()
    destination = Path(mkdtemp(prefix="cambridge-anki-update-", dir=parent))
    media = destination / "media"
    staged_tsv = destination / ".updates.tmp"
    output = destination / "updates.tsv"
    audio_names = {}
    sources = {}
    try:
        media.mkdir()
        with staged_tsv.open("w", encoding="utf-8", newline="") as stream:
            _write_update_header(stream, notes, audio_column)
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_ALL)
            for note, choice in selected:
                check_cancelled()
                audio = choice.pronunciation
                if audio.id not in audio_names:
                    content = prepare_audio(choice)
                    if not is_mp3(content):
                        raise ValueError(f"Invalid MP3 for {audio.url}")
                    name = f"cambridge-audio-{hashlib.sha256(content).hexdigest()}.mp3"
                    path = media / name
                    if not path.exists():
                        path.write_bytes(content)
                    audio_names[audio.id] = name
                name = audio_names[audio.id]
                sources[f"{name}\t{choice.entry.source_url or BASE_URL}\taudio: {audio.url}"] = None
                values = list(note.values)
                values[audio_column] = f"[sound:{name}]"
                # The leading empty cell makes Anki skip rows with default mapping.
                writer.writerow(("", *values))
        (destination / "SOURCES.txt").write_text(
            SOURCES + "\n" + "\n".join(sources) + "\n", encoding="utf-8"
        )
        (destination / "IMPORT.txt").write_text(
            IMPORT_INSTRUCTIONS.format(
                audio_field=notes.field_columns.index(audio_column) + 1,
                audio_column=IMPORT_AUDIO_COLUMN,
                keep_column=KEEP_VALUE_COLUMN,
            ),
            encoding="utf-8",
        )
        check_cancelled()
        staged_tsv.replace(output)
    except BaseException:
        shutil.rmtree(destination, ignore_errors=True)
        raise
    return output
