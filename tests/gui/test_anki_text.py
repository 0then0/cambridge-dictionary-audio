"""Round-trip synthetic notes exported by Anki 26.09.4 with all export options."""

import csv
import re
from itertools import chain
from pathlib import Path
from unittest.mock import Mock

import pytest

pytest.importorskip("PySide6", reason="Install the gui group to run desktop tests")

from cambridge_audio.dictionary import dictionary_url, parse_entries, variants  # noqa: E402
from cambridge_audio.gui.anki_text import export_anki_updates, read_anki_notes  # noqa: E402
from tests.core.test_batch import LEAD  # noqa: E402

ANKI_EXPORT = Path(__file__).with_name("fixtures") / "anki-notes.txt"


def read_updates(path):
    with path.open(encoding="utf-8", newline="") as stream:
        headers = {}
        line = stream.readline()
        while line.startswith("#"):
            key, value = line[1:].rstrip("\n").split(":", 1)
            headers[key] = value
            line = stream.readline()
        return headers, list(csv.reader(chain((line,), stream), delimiter="\t", strict=True))


def test_updates_preserve_guid_html_media_tags_and_multiline_fields(tmp_path, mp3):
    original = ANKI_EXPORT.read_bytes()
    notes = read_anki_notes(ANKI_EXPORT)
    assert notes.field_columns == (3, 4, 5)
    word, _, audio = notes.field_columns
    preview = notes.preview(word, audio, "en")
    assert [row.query for row in preview] == ["lead", "lead", "", "good morning"]
    assert preview[2].issue == "Audio field already filled"
    first, second = notes.notes[:2]
    assert first.values[0] != second.values[0]
    assert second.line == first.line + 2
    assert first.values[4] == '<span title="quote">metal</span>\tA\n#one <img src="diagram.png">'
    assert first.values[6] == "CDA-test role::metal"

    recordings = variants(parse_entries(LEAD, dictionary_url("lead")), "us")
    metal = next(v for v in recordings if v.entry.definition == "a metal")
    verb = next(v for v in recordings if v.entry.definition == "to guide")
    sounds = {recording.id: mp3 + recording.id.encode() for recording in (metal, verb)}
    output = export_anki_updates(
        notes,
        word,
        audio,
        {first.line: metal, second.line: verb},
        tmp_path,
        lambda choice: sounds[choice.id],
    )
    headers, rows = read_updates(output)
    assert headers == {
        "separator": "tab",
        "html": "true",
        "if matches": "update current",
        "guid column": "2",
        "tags column": "9",
        "columns": "\t".join(
            [
                "CDA: Mapping required",
                "CDA: GUID",
                "CDA: Exported note type",
                "CDA: Exported deck",
                "CDA: Exported field 1",
                "CDA: Exported field 2",
                "CDA: Import audio",
                "CDA: Exported tags",
                "CDA: Keep existing value",
            ]
        ),
    }
    assert len(rows) == 2  # Skip the filled field and the note with no chosen recording.
    filenames = set()
    for row, note, recording in zip(rows, (first, second), (metal, verb), strict=True):
        assert row[0] == ""  # Default mapping skips the row.
        assert len(row) == len(headers["columns"].split("\t")) - 1
        values = row[1:]  # The trailing Keep existing value column has no cell.
        assert values[:audio] + values[audio + 1 :] == list(
            note.values[:audio] + note.values[audio + 1 :]
        )
        filename = re.fullmatch(r"\[sound:(cambridge-audio-[0-9a-f]{64}\.mp3)\]", values[audio])[1]
        assert (output.parent / "media" / filename).read_bytes() == sounds[recording.id]
        filenames.add(filename)
    assert {path.name for path in (output.parent / "media").iterdir()} == filenames
    sources = (output.parent / "SOURCES.txt").read_text(encoding="utf-8")
    assert "Apache-2.0 license does not apply" in sources
    assert metal.entry.source_url in sources
    assert verb.pronunciation.url in sources
    assert ANKI_EXPORT.read_bytes() == original
    instructions = (output.parent / "IMPORT.txt").read_text(encoding="utf-8")
    assert 'map note field\n   3 to "CDA: Import audio"' in instructions
    assert 'map it to "CDA: Keep existing value"' in instructions


def test_invalid_duplicate_and_wrong_width_rows_are_rejected_before_fetching(tmp_path):
    source = tmp_path / "source.txt"
    source.write_text(
        "#separator:tab\n#html:true\n#guid column:1\n#tags column:4\n"
        "good\tlead\t\tmetal\n"
        "twice\tlead\t\tmetal\n"
        "twice\tlead\t\tverb\n"
        "with space\tlead\t\tmetal\n"
        "\tlead\t\tmetal\n"
        "short\tlead\t\tmetal\n"
        "short\tlead\n",
        encoding="utf-8",
    )
    notes = read_anki_notes(source)
    assert [(row.line, row.issue) for row in notes.notes] == [
        (5, ""),
        (6, "Duplicate GUID"),
        (7, "Duplicate GUID"),
        (8, "Invalid GUID"),
        (9, "Invalid GUID"),
        (10, "Duplicate GUID"),
        (11, "Expected 4 columns"),
    ]
    fetch = Mock()
    choice = variants(parse_entries(LEAD, dictionary_url("lead")), "us")[0]
    with pytest.raises(ValueError, match="eligible row"):
        export_anki_updates(notes, 1, 2, {5: choice, 6: choice}, tmp_path, fetch)
    assert list(tmp_path.iterdir()) == [source]
    fetch.assert_not_called()


@pytest.mark.parametrize(
    ("header", "rows", "message"),
    [
        ("", "some\tlead\t\n", "unique identifiers"),
        ("#guid column:2\n", "some\tlead\t\n", "Invalid Anki export header"),
        ("#guid column:1\n#deck column:1\n", "some\tlead\t\n", "Invalid Anki export header"),
        ("#guid column:1\n", 'some\tlead\t"unterminated', "Invalid UTF-8 or TSV"),
        ("#guid column:1\n", "some\tlead\t\ntwo\tlead\n", "Cannot determine the note fields"),
        (
            "#guid column:1\n#notetype column:2\n",
            "some\tType A\tlead\t\ntwo\tType B\tlead\t\n",
            "single type",
        ),
    ],
)
def test_invalid_or_ambiguous_source_blocks_export(tmp_path, header, rows, message):
    source = tmp_path / "source.txt"
    source.write_text("#separator:tab\n#html:true\n" + header + rows, encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        read_anki_notes(source)


def test_mapping_and_mp3_validation_with_guid_only_metadata(tmp_path, mp3):
    source = tmp_path / "source.txt"
    source.write_bytes(
        b"\xef\xbb\xbf#separator:Tab\r\n#html:true\r\n#guid column:1\r\n"
        b'"#someguid"\t<b>le</b>ad\t\r\nother\tlead\t \r\n'
    )
    notes = read_anki_notes(source)
    assert notes.field_columns == (1, 2)
    assert notes.preview(1, 2, "en")[0].query == "lead"
    assert notes.preview(1, 2, "en")[1].issue == "Audio field already filled"
    for word, audio in ((1, 1), (0, 2), (1, 3)):
        with pytest.raises(ValueError, match="two different note fields"):
            notes.preview(word, audio, "en")
    choice = variants(parse_entries(LEAD, dictionary_url("lead")), "us")[0]
    with pytest.raises(ValueError, match="Invalid MP3"):
        export_anki_updates(notes, 1, 2, {4: choice}, tmp_path, lambda _: b"invalid")
    assert set(tmp_path.iterdir()) == {source}
    output = export_anki_updates(notes, 1, 2, {4: choice}, tmp_path, lambda _: mp3)
    assert read_updates(output)[1][0][:2] == ["", "#someguid"]


def test_large_html_field_and_empty_first_field_round_trip(tmp_path, mp3):
    source = tmp_path / "source.txt"
    previous_limit = csv.field_size_limit()
    details = '<p title="example">' + "x" * (previous_limit + 1) + "\t\n</p>"
    with source.open("w", encoding="utf-8", newline="") as stream:
        stream.write("#separator:tab\n#html:true\n#guid column:1\n")
        csv.writer(stream, delimiter="\t").writerow(("guid", "", "lead", details, ""))
    notes = read_anki_notes(source)
    assert notes.notes[0].values == ("guid", "", "lead", details, "")
    assert notes.preview(2, 4, "en")[0].query == "lead"
    assert csv.field_size_limit() == previous_limit
    choice = variants(parse_entries(LEAD, dictionary_url("lead")), "us")[0]
    output = export_anki_updates(notes, 2, 4, {4: choice}, tmp_path, lambda _: mp3)
    assert details.replace('"', '""') in output.read_text(encoding="utf-8")
