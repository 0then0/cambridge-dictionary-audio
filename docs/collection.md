# Collection, translations and Anki

This guide explains how recordings are organized into a collection, how
translations work and how to export recordings to Anki. The desktop app,
the terminal interface and the command-line tool share the same collection
format. The browser extension only downloads MP3 files.

Commands below use the installed `cambridge-audio` tool; from a source checkout
use `uv run -m cambridge_audio` instead.

## Choose a meaning and audio

Enter a word and choose **Find** in the GUI or TUI. Meanings appear beneath the
result, grouped by part of speech. Selecting a meaning immediately shows its full
definition, IPA and available translation. Use US/UK and **Play** before
**Save meaning**. **Other pronunciation** appears only when the selected meaning
has several distinct recordings for that accent. Already saved choices are marked.
A missing accent is not replaced with another accent's recording. If its download
fails in the GUI, switching back opens the saved accent without a network request.
After saving a meaning, the GUI hides the selection list; use **Choose meaning**
to open it again.

Opening a saved word works offline. To search all meanings again, use
**Choose meaning** in the GUI or **Ctrl+O** in the TUI. Select saved collection
entries individually to edit their translation or export them. Technical IDs are
shown only by the CLI's diagnostic listing, not in ordinary interface labels.

```sh
cambridge-audio lead --list-variants
cambridge-audio lead --sense SENSE_ID --audio AUDIO_ID --preview
cambridge-audio lead --sense SENSE_ID --audio AUDIO_ID
cambridge-audio lead --variant CHOICE_ID
```

The listing contains the combined choice ID, `sense=…` and `audio=…`.
`--sense` chooses a meaning; `--audio` chooses its recording. If more than one
choice remains, the CLI lists choices and exits with status 1. `--variant` remains
supported. `--preview` plays from a temporary cache without adding a collection
entry. Without it, one unambiguous CLI choice is saved immediately. `--accent both`
saves both accents when each has one choice; an explicit audio/choice ID selects
only that recording. `--overwrite` requests a fresh download. The plain interactive
prompt shows numbered choices rather than technical IDs.

Meanings stay linked to their source dictionary blocks: for example, the metal
and verb senses of “lead” keep their respective recordings. Two meanings of
“bank” may reference one MP3. Audio identity uses accent and source URL, never IPA
alone. Selecting another meaning reuses verified local audio, including after a
restart. Missing audio, invalid signatures and checksum mismatches trigger repair.
Explicitly replacing shared audio affects all entries referencing that file.

### Add a word list (desktop)

**Word list...** next to **Find** opens a dialog for several words at once. Paste
one word or phrase per line and choose US, UK or both; the dialog starts with the
main window's pronunciation setting. Lines are normalized like single searches.
Empty lines are ignored, repeated lines are merged and reported, and invalid lines
must be fixed before searching. A list may contain up to 100 different queries;
a longer list is rejected, never shortened silently.

**Search** looks words up one at a time with the usual request spacing, timeouts
and rate-limit handling. Each line shows its state: waiting, searching, found,
choose meanings, no result or search failed. A missing dictionary entry is shown as
“No result”, separately from network and service errors. Search failures can be
retried; completed searches are not repeated.

Select a word to see its meanings with part of speech, definition and IPA per
accent. Check the meanings to save; several meanings of one word are allowed.
Nothing is selected automatically when a word has several meanings, and a meaning
with several recordings of one accent requires choosing one of them. Only a word
with a single meaning and one recording per accent is preselected. A missing accent
is shown as not available and is not replaced with the other accent. **Play** uses
the same disposable preview as single searches and does not add collection entries.
Meanings already in the collection are marked.

**Selected for saving** lists every chosen meaning and accent. Nothing is saved
until **Save** is pressed. Saving goes to the current collection folder through
the same service as **Save meaning**, one recording at a time: meanings already
saved are left unchanged, including personal translations, and meanings sharing a
pronunciation reuse one MP3. The destination and options are fixed when saving
starts. The summary counts saved recordings, recordings already in the collection,
skipped queries and failures. A failed recording can be retried without
repeating recordings that were saved; the dialog lists what a retry repeats.
If translation is enabled in the main window, a translation failure is reported
separately and does not affect the saved audio.

**Cancel** stops before the next request or recording; recordings already saved
remain. A request in progress finishes or reaches its timeout first. Closing the
dialog while it works cancels the same way and closes it once the current request
ends; the main window stays unavailable until then. Batch results are kept only
while the dialog is open. Word lists are available in the desktop app only.

### Storage and existing collections

Collection entries have permanent local IDs and separate JSON v3 metadata.
Their `audio_file` may point to the same MP3. Keep JSON files and MP3s together
when moving or backing up the collection. For CLI selection, use the entry's JSON
path with `--recording`; an MP3 path is accepted only when it identifies one meaning.
Filenames remain portable across Windows, macOS and Linux.

Cambridge block and sense IDs identify source entries when available. Changing a
definition, translation or pronunciation list does not change these identities.
Without source IDs, the fallback uses the page, headword, part of speech and block
occurrence, then a definition fingerprint. Such a fallback cannot safely identify
a rewritten or reordered ambiguous source entry. Existing local IDs remain stored;
unmatched choices are never automatically merged. Select the saved record and
choose its updated meaning explicitly when a source match is unavailable. In the
CLI use `cambridge-audio WORD --update-recording PATH_TO_ENTRY.json --sense SENSE_ID
--audio AUDIO_ID --output-dir downloads` (as one command). The saved local ID and
personal translation are retained.

Old v1/v2 sidecars, MP3-only collections and symlink aliases remain readable.
Opening them does not rewrite them. A later metadata save upgrades only that
sidecar atomically, retaining the original collection/export ID, user translations,
source selections and unknown translation languages. Failed replacement retains
the previous JSON; repeating an update is safe. Old duplicate MP3s are not removed
or consolidated automatically. Deleting one collection entry retains audio used
by another entry.

## Backups and transfer

Use **Back up / transfer collection** in the desktop GUI to export or import a
`.cda` archive. Export includes recording metadata, personal translations, shared
MP3s and Anki identity mappings. Import previews added, unchanged and conflicting
entries before applying changes. Choose whether to retain the existing or incoming
version for each conflict; device timestamps do not choose a winner automatically.

The CLI separates preview from applying the import:

```sh
cambridge-audio --output-dir downloads --export-collection ../backup.cda
cambridge-audio --output-dir restored --import-collection ../backup.cda
cambridge-audio --output-dir restored --import-collection ../backup.cda --apply-import
cambridge-audio --output-dir restored --import-collection ../backup.cda --apply-import \
  --resolve-conflict ID=existing
```

Export keeps an existing file unless you allow replacement. The desktop app asks
before replacing a file (**Keep existing** is the default; cancelling the file dialog
or choosing **Keep existing** exports nothing and leaves the file as it was). On the
CLI add `--replace-bundle`; without it the command fails and reports the existing file.
The previous file stays in place until the new archive is complete and validated, and
a failed export (for example a full disk) does not change it. If the system file dialog
also asks about replacement, the application's own confirmation follows it, because the
dialog does not tell the application what you answered.

To restore a collection, use **Import collection bundle** in the desktop app or
`--import-collection` on the CLI, review the preview and choose how to resolve each
conflict.

Use `ID=incoming` to replace that entry with its archive version. A successful
import retains the previous collection as a sibling backup directory. Export a
backup before moving application data or uninstalling an app.

[Android and iOS](mobile/README.md#backups-transfer-and-anki) use the same `.cda`
format through native file and share controls. The
[storage specification](mobile/storage.md) describes archive limits, checksums,
conflict detection and recovery.

## Translation lookup and editing

Lookup order: personal translation for this sense and language, usable saved
cache, Cambridge bilingual dictionary, installed local WikDict. Audio saving and
playback do not depend on a successful translation. A local fallback keeps the
Cambridge error visible. Missing translation, network failure, blocking, missing
local dictionary and corrupt local dictionary produce separate statuses.

The application supports English words and definitions with optional Russian
translations. The GUI has a **Show Russian translation** checkbox under the search
field; the offline dictionary status and **Install WikDict** are in **Settings**.
No free-form language field is shown.
The TUI offers the same Russian translation toggle in its recording panel and
Settings. English definitions remain visible when translation is off. Interface
language (`--lang`) is independent of this toggle.

The checkbox shows and hides cached Russian results immediately, without repeating
requests for a usable cache. CLI: `--translation russian` enables translation;
`ru` and `русский` are accepted aliases. Other translation languages are rejected
before network access. Existing foreign-language caches and personal edits remain
in JSON with their original language and source; they are not relabeled or deleted.

Translations are resolved against the selected English definition and part of
speech before saving. Matching ignores punctuation, spacing and case. Distinctive
shared words and phrases can also resolve differently worded noun definitions,
provided there is no close competing translation or conflicting negation. Other
parts of speech require a normalized exact definition or an explicit choice:
word overlap cannot establish the direction of an action such as paying versus
receiving. This is a conservative lexical comparison, not a semantic model;
some paraphrases remain unresolved.
Cambridge and installed WikDict use the same matching rules. Dictionary sense IDs
from different pages are not assumed to identify the same meaning.

GUI/TUI previews show the resolved translation next to the English meaning.
**Save meaning** saves that translation together with the audio, without another
translation request. Several Russian formulations for the same matched meaning
are kept together. When no match is reliable, the main panel says so and hides
other source meanings. Saving English and audio remains available. GUI:
**Find translation** opens source candidates; **Edit translation** accepts personal
text. TUI: **Ctrl+T** offers the same optional choices, including before saving.
For a saved entry, these actions remain available without downloading the audio
again. If Anki export asks for a translation choice, open that entry and use
**Find translation** to confirm a source candidate or **Edit translation** to
provide personal text, then export again. For example, an unresolved `good morning`
can be given the personal translation `доброе утро`.
Hiding the translation before saving preserves any prepared translation or
personal text; it does not start another translation request.
Technical source IDs remain available in CLI output and storage.

Confirmed source choices, resolved translations and personal edits are reused
across pronunciations of the same meaning. Personal edits take priority; a late
lookup cannot replace an explicit choice. New personal text takes priority over
an inherited source choice, while edits made during a download are retained.
Among dictionary results, explicit choices precede automatic matches and
unresolved candidates. Unresolved Cambridge caches can use installed WikDict
without repeating the Cambridge request. Old caches with source glosses are
re-evaluated when read without rewriting existing files or personal choices.
Translations saved by early versions without source-sense metadata are used as they are.
Unresolved choices still need confirmation before Anki export.

CLI examples, without any audio download:

```sh
cambridge-audio --recording downloads/hello.us.mp3 --translation russian --translate-saved
cambridge-audio --recording downloads/hello.us.mp3 --translation russian --set-translation "привет"
cambridge-audio --recording downloads/hello.us.mp3 --translation russian --reset-translation
cambridge-audio --recording downloads/hello.us.mp3 --translation russian --choose-translation SOURCE_SENSE_ID
```

Personal edits apply to a sense and language, shared by saved pronunciations of
that same sense in the folder, including pronunciations saved after the edit.
Other meanings and languages are untouched. They
survive restart, automatic lookup and redownload. Reset removes only the personal
edit so the original cached dictionary result becomes available again.

## Install the local dictionary

The supported translation direction is **English → Russian**, both for
Cambridge online lookup and the verified local WikDict package.

```sh
cambridge-audio --dictionary-info
cambridge-audio --install-dictionary
cambridge-audio --recording downloads/hello.us.mp3 --translation russian --translate-saved --offline
```

The CLI prints the version, download size, source URL and license before
installation. GUI: **Install WikDict**. TUI: **Ctrl+D**. Both show the package
information before confirmation; the GUI reports downloaded bytes. Installation
is explicit; normal lookup never downloads a dictionary. No API key is needed.
If the package is already installed or damaged, the app asks before downloading
it again; declining leaves the existing file untouched.
Use `--dictionary-dir PATH` to override the platform data directory in CLI/TUI.

The pinned package is `en-ru.sqlite3`, version `2_2026-06`, **20.9 MB** (20,938,752 bytes)
(about 20 MiB). SHA-256:
`3f65395883b996131c9b7a7b7b7c14c1b4458c892fae0050decd71dc0a3b4b0a`.
The application downloads only this pair, without the large English morphology
DB or a full Wiktionary dump. It queries exact source forms; a Cambridge headword
is used as a lemma only when explicitly supplied by Cambridge, with no stemming.

The download is staged beside the destination, bounded by the expected size,
verified by size, pinned SHA-256 and SQLite integrity/schema checks, then replaced
atomically. An interrupted download or failed update leaves an existing package
intact. Lookup verifies the installed package and opens it read-only. Attribution
is installed in `WIKDICT-LICENSE.txt` beside the database.

Default locations:

- Windows: `%LOCALAPPDATA%/cambridge-dictionary-audio/dictionaries`.
- macOS: `~/Library/Application Support/cambridge-dictionary-audio/dictionaries`.
- Linux: `$XDG_DATA_HOME/cambridge-dictionary-audio/dictionaries`, defaulting to
  `~/.local/share/cambridge-dictionary-audio/dictionaries`.

See [data sources and licenses](data-sources.md). WikDict data is CC BY-SA 4.0,
separate from the application's Apache-2.0 code.

## Errors and diagnostics

GUI and TUI errors show a short explanation and an appropriate action, such as
retrying later, checking the connection or choosing another folder. This applies
to translation, audio, collection files, exports and unexpected failures.

**Technical details** is available when an error occurs. In the GUI, expand it
next to the error message to read and copy the original diagnostic. In the TUI, the same
button opens a scrollable dialog; Escape closes it. Details include the original
error and, when available, its underlying cause. They remain hidden by default
and are updated for the current operation. Explanations follow the interface
language; the original diagnostic is shown unchanged. The CLI prints the
diagnostic directly.

## Add pronunciation to existing Anki notes

1. In Anki **Browse**, select notes of one type with separate word and audio
   fields. Export them as **Notes in Plain Text**. Enable **Include unique
   identifier** and **Include HTML and media references**. Include tags to carry
   their values through and include the note type to validate the selection and
   identify the type on import.
2. In the Cambridge Dictionary Audio desktop app, click **Update Anki notes...**
   and open the export. Choose the word or phrase field and the audio field.
   The field numbers follow the note type's field order, and the menu shows a
   sample from each field.
3. Choose a pronunciation filter and click **Search**. Select a row by line
   number and GUID to see its fields. Choose a recording when there are several
   meanings or pronunciations. **Will update** marks each row included in the
   result. Rows with any content in the audio field, invalid or duplicate GUIDs,
   or no selected recording are skipped.
4. Click **Export** and choose a parent folder. Open the new
   `cambridge-anki-update-…` folder. Copy the MP3s from `media/` directly into
   the original profile's `collection.media` folder.
5. In that profile, open `updates.tsv` directly in Anki's importer. Select the
   original note type and deck. Confirm Tab separation, **Allow HTML in
   fields**, **Existing notes** set to **Update**, and column 2 as the GUID.
6. Under **Field Mapping**, map your audio field to **CDA: Import audio**.
   If the first field is a different field, map it to **CDA: Keep existing value**.
   Set the remaining fields and **Tags** to **Nothing**. Leave extra import
   tags empty. The import summary should report zero added notes. If it
   reports additions, undo the import and check the profile and mappings.

The TSV keeps the other exported values for reference. With the mapping above,
Anki updates the audio field and keeps the original values and tags in the
collection, including content omitted from its text export. Import while the
target audio fields are still empty.
Existing cards retain their scheduling and review history when Anki matches
the notes by GUID. Use a card template that plays the audio field and already
generates the cards you study. Anki can generate an additional card if a
template starts producing a front only after the audio field is filled.

`IMPORT.txt` repeats the import steps. `SOURCES.txt` lists the Cambridge
entry and MP3 URLs and the data-license notices.
[Anki's GUID import documentation](https://docs.ankiweb.net/manual/importing/text-files#guid-column)

## Export to Anki

In the desktop app, open **Export to Anki** and choose **Selected recording**,
**Whole collection** or **Choose recordings...**. Under **Card type (.apkg)**,
choose one mode for the entire package.

- **Standard (word first)** is the default. The front shows the word and the
  answer includes the pronunciation audio.
- **Listening (audio only)** puts only Anki's audio player on the front. With
  autoplay enabled, you hear the pronunciation when the card appears. Use the
  play button to listen again. **Show Answer** reveals the word without playing
  the recording a second time.

Both answers show IPA, accent, part of speech, definition, the selected
translation and a collapsed **Source** section with attribution.

In **Choose recordings...**, filter by word or phrase and check the entries
you want. Use the definition, part of speech and accent to distinguish entries
with the same word.
**Selected for export** shows every checked entry, including entries hidden by
the filter. Use **Clear selection** to uncheck them all.

The dialog shows the selected count and an **Anki tag (optional)** field.
Enter one tag such as `chapter-7` to apply it to every note in the package.
Use up to 64 ASCII letters, digits, hyphens or underscores. Surrounding
whitespace is trimmed. The names `marked`, `leech` and `none` are reserved,
regardless of case. Leave the field blank for an untagged package.

Review the selection, click **Export** and save the `.apkg`. If a selected entry
or its audio is unavailable, use **Refresh** in the collection before trying again.
In standard mode, the selected-recording and whole-collection options also offer
TSV. CLI, TUI and mobile packages keep the standard word-first format.

Import the package in Anki with **File → Import**. Export works without Anki
running, and the package includes the note type and audio. In Anki's **Browse**
window, search for `tag:chapter-7` to find notes with that tag.
[Anki search syntax](https://docs.ankiweb.net/manual/searching#tags-decks-cards-and-notes)

```sh
cambridge-audio --output-dir downloads --export-anki exports/my-deck.apkg
cambridge-audio --recording downloads/ENTRY.us.json --export-anki exports/selected.apkg
cambridge-audio --output-dir downloads --export-anki exports/tsv --export-format tsv
```

### Using both modes in one deck

1. Export the same entries twice, once in each mode. Save the two packages
   under different names, such as `cambridge-anki.apkg` and `cambridge-listening.apkg`.
2. Import both files into the same Anki profile. Each entry now has two notes
   and two independently scheduled cards in **Cambridge Dictionary Audio**.
   Each package uses one note type with one template and includes each distinct
   MP3 once.
3. After editing a translation in **Collection**, export just the mode you
   want to update. Import it with **Update notes** set to **If newer**.
   The other mode keeps its previous translation. To update both, repeat for
   the other mode.

Each mode has its own note type and GUID namespace. The templates support
light and night mode. Text is HTML-escaped, including personal translations
and attribution in the Source field. The deck overview also has a collapsed
Source section.

Within each mode, the note type, field IDs, template ID/ordinal and note GUIDs
are stable. Anki matches notes by GUID on reimport. The GUID uses the permanent
local collection ID and stays the same when you edit a translation or move the
collection. Keep the note type's fields and single card template intact.
Existing card scheduling and review history are retained when matching notes are
updated; see [Anki compatibility](#anki-compatibility). Study progress and
reverse cards are not exported.

### Reimport and personal edits

Anki's import options control updates to **notes** and **note types** separately.
The following behaviour was verified in Anki 26.09.3:

- **If newer** for notes: a more recent Anki edit survives an older package, but a
  newer export replaces the note's exported fields, including personal edits in
  Anki. This is not a field-by-field merge.
- **Always** for notes: matching notes receive the exported contents even if the
  Anki edit is newer.
- **Never** for notes: personal contents in Anki remain, but Cambridge updates to
  translation, definition, Audio and Source do not apply to those notes.
- **If newer** for note types: the export's fixed older note-type timestamp lets
  newer custom CSS and template edits in Anki survive. **Never** explicitly keeps
  the existing note type. **Always** can replace custom CSS and templates with the
  exported versions.

For ordinary updates, keep **If newer** for notes. Use **Never** for note types
when you want to retain an existing layout, including an older template that
renders `{{Source}}`. To keep a personal translation through future exports, edit
it in the Cambridge collection, which supplies the exported contents. Editing it
only in Anki does not guarantee preservation on the next import. Import option
labels may differ by Anki version or interface language.

In Anki 26.09.4, updating a note replaces its tags with those from the package.
With overlapping exports tagged `chapter-7` and `chapter-8`, **If newer** leaves
the shared note with `chapter-8` when the second package is newer. **Always**
also applies `chapter-8`. **Never** keeps `chapter-7`, as does **If newer** when
the local note is newer. Updating from an untagged package clears the note's
tags. Keeping both batch tags requires a separate step after import. Select the
shared note in **Browse** and add the missing tag with **Notes → Add Tags**.
[Anki browser actions](https://docs.ankiweb.net/manual/browsing#notes)

Missing/damaged MP3s or unresolved translation choices fail the export before
replacing the previous package. Existing files are replaced only if recognized as
this application's exports. Sources and license notices are included in each
note's Source field, the deck description and `SOURCES.txt` inside the package.

### Additional TSV export

GUI: select **TSV** in the save dialog. TUI: use a destination ending in `.tsv`;
this creates a folder with that suffix removed. CLI: use `--export-format tsv`
and a folder path. The folder contains `collection.tsv`, `media/`, `IMPORT.txt`
and `SOURCES.txt`. Follow `IMPORT.txt` to create the nine fields, copy the MP3s
and import with Tab separation and HTML enabled. ID remains the first field;
repeat TSV imports match the same note type and ID and retain scheduling.
Do not map the first field to Anki's internal GUID.

### Existing notes imported from TSV

Importing an ordinary new `.apkg` over older TSV notes can create duplicates:
TSV matched the first field, while packages match Anki GUIDs. Changing note type
alone does not establish that correspondence. Do not delete cards with learning
history to work around this difference. Continuing to update those notes with TSV
is supported.

For an explicit transition with the original nine fields and one normal card:

1. In Anki, export the relevant old deck as **Anki Deck Package (.apkg)** with
   **Support older Anki versions** enabled. Keep a backup. This is a copy of the
   collection; the tool never opens your live Anki database.
2. Run the following once, using the same local collection that produced the TSV:

   ```sh
   cambridge-audio --output-dir downloads --anki-reference old-from-anki.apkg
   cambridge-audio --output-dir downloads --export-anki updated.apkg
   ```

3. Import `updated.apkg` in the original Anki profile. Use update-existing-notes
   behaviour, and keep note types unchanged. Standard packages use the exported
   GUID and original note type for each mapped ID. Listening packages always
   use their own identities.

The command reports the number of mapped notes. It skips listening notes by
GUID before matching exact first-field IDs. If the reference contains only
listening notes, no mapping is written. Duplicate TSV IDs, incompatible schemas
and conflicting prior mappings are
rejected before writing. Unmatched local entries remain new package notes; compare
the mapped count with the old notes you intend to move. Store the generated
`.anki-mapping.json` with the collection and use it for all later exports. Migration
does not rewrite the reference package, delete notes or touch review history.
Collections with extra fields or multiple card templates should keep using TSV.

<a id="verified-anki-round-trip"></a>

### Anki compatibility

In Anki Desktop 26.11, importing both modes into a fresh profile, reviewing
both cards and reimporting only the listening package updated its translation
while preserving both cards' IDs, schedules and review logs. **Update notes**
and **Update note types** were both **If newer**. **Merge note types**, learning
progress and deck preset imports were off.

Package interoperability is checked against the Anki 26.09.3 backend using
isolated test collections. Checks cover note/card identities, shared media,
scheduler-created review history, repeated imports, updated fields and audio,
custom templates and migration from the original TSV format.

The compatibility model depends on stable collection IDs and the original nine
fields with one card template. Anki's import settings determine which contents
are replaced. Other note layouts should continue using the TSV workflow unless
an explicit mapping supports their schema. Audio quality, device playback and
Anki sync are separate from package compatibility checks.

See [mobile testing](mobile/readiness.md#anki-integration) for the cross-platform
Anki integration script. Anki documents package and text import behaviour in its
[package manual](https://docs.ankiweb.net/manual/importing/packaged-decks) and
[text import manual](https://docs.ankiweb.net/manual/importing/text-files).
