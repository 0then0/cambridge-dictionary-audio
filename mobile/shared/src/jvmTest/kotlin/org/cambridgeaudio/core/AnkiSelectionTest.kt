package org.cambridgeaudio.core

import java.io.File
import java.nio.file.Files
import java.util.zip.ZipFile
import kotlin.test.*
import kotlinx.serialization.json.*

class AnkiSelectionTest {
    private val tmp = Files.createTempDirectory("cda-selection").toFile()
    private val platform = TestPlatform()
    private val engine = Engine(File(tmp, "collection").path, File(tmp, "cache").path, platform)
    private val exporter = AnkiExporter(engine)
    private val output = File(tmp, "selected.apkg")

    @AfterTest
    fun cleanup() {
        tmp.deleteRecursively()
    }

    private fun save(word: String, definition: String, accent: String, segment: String): String {
        val id = stableId(word, definition, accent)
        val audio = "$word.$accent.mp3"
        val bytes = javaClass.classLoader.getResource("fixtures/segment-$segment.mp3")!!.readBytes()
        engine.storage.atomic(engine.storage.root / audio, bytes)
        engine.storage.save(
            document(
                "version" to 3,
                "variant_id" to id,
                "word" to word,
                "definition" to definition,
                "accent" to accent,
                "metadata_path" to "$id.$accent.json",
                "audio_file" to audio,
                "audio_sha256" to sha256(bytes),
            )
        )
        return id
    }

    @Test
    fun onlyCheckedVariantsKeepTheirGuidsAndAudio() {
        val us = save("bank", "financial institution", "us", "b")
        val uk = save("bank", "financial institution", "uk", "a")
        val river = save("bank", "side of a river", "us", "b")
        val bay = save("bay", "part of the coast", "us", "b")
        save("port", "harbour", "uk", "a")
        assertEquals(5, engine.storage.scan().size)
        val adopted = "bQ2x9AApFz"
        engine.storage.atomicJson(
            engine.storage.root / ".anki-mapping.json",
            document("version" to 1, "notes" to document(uk to document("guid" to adopted))),
        )

        val selection = AnkiSelection().toggled(us).toggled(uk).toggled(bay).toggled(us)
        assertEquals(2, selection.count)
        assertTrue(selection.includes(uk))
        assertFalse(selection.includes(us))
        assertFalse(selection.includes(river))
        exporter.exportSelectedApkg(output.path, selection)
        ZipFile(output).use { zip ->
            fun bytes(name: String) = zip.getInputStream(zip.getEntry(name)).use { it.readBytes() }
            val media = obj(bytes("media").decodeToString())
            assertEquals(2, media.size)
            val db = File(tmp, "check.anki2")
            db.writeBytes(bytes("collection.anki2"))
            val rows =
                json
                    .parseToJsonElement(
                        platform.sqliteQuery(db.path, "SELECT guid,flds FROM notes", emptyList())
                    )
                    .jsonArray
            assertEquals(2, rows.size)
            val expected = mapOf(uk to adopted, bay to ankiGuid(bay))
            val used = mutableSetOf<String>()
            val exported = rows.map { row ->
                val fields = row.jsonArray[1].jsonPrimitive.content.split('\u001f')
                val id = fields[0]
                assertEquals(expected.getValue(id), row.jsonArray[0].jsonPrimitive.content)
                val record = engine.storage.identity(id)
                assertEquals(record.text("word"), fields[1])
                assertEquals(record.text("definition"), fields[3])
                assertEquals(record.text("accent").uppercase(), fields[6])
                val number = media.keys.single { fields[7] == "[sound:${media.text(it)}]" }
                used += number
                assertContentEquals(File(engine.audioPath(id)).readBytes(), bytes(number))
                id
            }
            assertEquals(expected.keys, exported.toSet())
            assertEquals(media.keys, used)
        }
        System.getenv("CDA_ACCEPTANCE_ROOT")?.let { output.copyTo(File(it, output.name)) }
    }

    @Test
    fun emptyMissingAndDamagedSelectionsNeverFallBackToOtherRecords() {
        val keep = save("bay", "part of the coast", "us", "b")
        val removed = save("bank", "financial institution", "uk", "a")
        val damaged = save("port", "harbour", "uk", "a")
        fun reject(selection: AnkiSelection, code: String) {
            val error =
                assertFailsWith<MobileError> {
                    exporter.exportSelectedApkg(output.path, selection)
                }
            assertEquals(code, error.code)
            assertFalse(output.exists())
        }
        val selection = AnkiSelection().toggled(keep)
        reject(selection.toggled(keep), "missing")
        val stale = selection.toggled(removed)
        assertNull(stale.withoutMissing(engine.storage.scan().map { it.text("variant_id") }))
        engine.deleteRecord(removed)
        reject(stale, "missing")
        val available = engine.storage.scan().map { it.text("variant_id") }
        val corrected = assertNotNull(stale.withoutMissing(available))
        assertEquals(1, corrected.count)
        assertTrue(corrected.includes(keep))
        reject(stale.toggled(keep).withoutMissing(available)!!, "missing")
        val broken = corrected.toggled(damaged)
        File(engine.audioPath(damaged)).writeText("ID3damaged")
        reject(broken, "audio")
        exporter.exportSelectedApkg(output.path, broken.toggled(damaged))
        assertTrue(output.isFile)
    }
}
