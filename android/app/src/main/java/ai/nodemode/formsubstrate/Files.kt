package ai.nodemode.formsubstrate

import android.content.ContentResolver
import android.content.Context
import android.net.Uri
import android.provider.DocumentsContract
import android.provider.OpenableColumns
import android.webkit.MimeTypeMap
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream

object Files {
    const val MAX_BYTES = 32L * 1024 * 1024
    private const val NAME_BYTES = 200
    private val unsafe = Regex("[\\p{Cntrl}/\\\\:*?\"<>|]")
    private val ending = Regex("^[a-z0-9]{1,10}$")
    private val EXTENSIONS = mapOf(
        "text/plain" to "txt",
        "text/markdown" to "md",
        "text/html" to "html",
        "text/css" to "css",
        "text/csv" to "csv",
        "application/json" to "json",
        "application/javascript" to "js",
        "text/javascript" to "js",
        "application/xml" to "xml",
        "text/xml" to "xml",
        "application/yaml" to "yaml",
        "application/x-yaml" to "yaml",
        "application/toml" to "toml",
        "application/x-sh" to "sh",
        "application/sql" to "sql",
    )

    class TooBig : Exception()

    fun home(context: Context): File = File(context.filesDir, "Projects").canonicalFile

    fun outbox(context: Context): File = File(context.filesDir, "FormSubstrate/Outbox").canonicalFile

    private fun within(context: Context, path: String): File? {
        val file = runCatching { File(path).canonicalFile }.getOrNull() ?: return null
        return file.takeIf { it.path == home(context).path || listOf(home(context), outbox(context)).any { root -> it.path.startsWith(root.path + File.separator) } }
    }

    fun inside(context: Context, path: String): File? = within(context, path)?.takeIf { it.isFile }

    fun insideFolder(context: Context, path: String): File? = within(context, path)?.takeIf { it.isDirectory }

    private fun clean(name: String): String {
        var kept = unsafe.replace(name, "_").trim('.', ' ')
        val tail = kept.substringAfterLast('.', "").let { if (it.length in 1..10) ".$it" else "" }
        kept = kept.removeSuffix(tail)
        while (kept.toByteArray().size > NAME_BYTES) kept = kept.dropLast(if (kept.last().isLowSurrogate()) 2 else 1)
        return kept + tail
    }

    fun displayName(context: Context, uri: Uri): String? = runCatching {
        context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { cursor ->
            if (cursor.moveToFirst()) cursor.getString(0) else null
        }
    }.getOrNull() ?: uri.lastPathSegment?.substringAfterLast('/')

    private fun size(context: Context, uri: Uri): Long? = runCatching {
        context.contentResolver.query(uri, arrayOf(OpenableColumns.SIZE), null, null, null)?.use { cursor ->
            if (cursor.moveToFirst() && !cursor.isNull(0)) cursor.getLong(0) else null
        }
    }.getOrNull()

    fun bringIn(context: Context, uri: Uri, mime: String?): File? {
        if (uri.scheme != ContentResolver.SCHEME_CONTENT) return null
        if ((size(context, uri) ?: 0L) > MAX_BYTES) throw TooBig()
        val given = displayName(context, uri)?.let { clean(it) }.orEmpty()
        val type = mime?.lowercase()?.substringBefore(';')?.trim()
        if (type != null && !type.startsWith("text/") && type !in EXTENSIONS) return null
        val known = given.substringAfterLast('.', "").lowercase().takeIf { ending.matches(it) }
        val ext = known ?: EXTENSIONS[type] ?: "txt"
        val stem = given.substringBeforeLast('.', given).ifEmpty { "Document" }
        val inbox = File(home(context), "Inbox").apply { mkdirs() }
        var target = File(inbox, "$stem.$ext")
        var n = 2
        while (target.exists()) target = File(inbox, "$stem ($n).$ext").also { n++ }
        val copied = runCatching {
            val input = context.contentResolver.openInputStream(uri) ?: return null
            input.use { source ->
                FileOutputStream(target).use { out ->
                    val buffer = ByteArray(64 * 1024)
                    var total = 0L
                    while (true) {
                        val read = source.read(buffer)
                        if (read < 0) break
                        total += read
                        if (total > MAX_BYTES) throw TooBig()
                        out.write(buffer, 0, read)
                    }
                }
            }
        }
        if (copied.isFailure) {
            target.delete()
            val err = copied.exceptionOrNull()
            if (err is TooBig) throw err
            return null
        }
        return target
    }

    fun copyOut(context: Context, file: File, uri: Uri): Boolean = runCatching {
        context.contentResolver.openOutputStream(uri, "wt")?.use { out -> FileInputStream(file).use { it.copyTo(out) } } != null
    }.getOrDefault(false)

    fun toShare(context: Context, file: File): File? = runCatching {
        if (file.path.startsWith(outbox(context).path + File.separator)) return file
        val folder = File(outbox(context), "share-${System.nanoTime()}").apply { mkdirs() }
        file.copyTo(File(folder, file.name))
    }.getOrNull()

    class Copied(val done: Int, val of: Int, val name: String)

    /** Links inside the folder are counted but not followed: they could lead out of it. */
    fun copyTree(context: Context, from: File, tree: Uri): Copied {
        val resolver = context.contentResolver
        val root = DocumentsContract.buildDocumentUriUsingTree(tree, DocumentsContract.getTreeDocumentId(tree))
        val name = freeName(from.name, childNames(context, tree))
        val top = runCatching { DocumentsContract.createDocument(resolver, root, DocumentsContract.Document.MIME_TYPE_DIR, name) }.getOrNull()
        var done = 0
        var of = 0
        fun into(folder: File, parent: Uri?) {
            for (child in folder.listFiles().orEmpty().sortedBy { it.name }) {
                val link = java.nio.file.Files.isSymbolicLink(child.toPath())
                val nested = child.isDirectory && !link
                if (!nested) of++
                if (link) continue
                val mime = if (nested) DocumentsContract.Document.MIME_TYPE_DIR else mimeOf(child.name)
                val made = parent?.let { runCatching { DocumentsContract.createDocument(resolver, it, mime, child.name) }.getOrNull() }
                if (nested) into(child, made) else if (made != null && copyOut(context, child, made)) done++
            }
        }
        into(from, top)
        return Copied(done, of, top?.let { displayName(context, it) } ?: name)
    }

    fun mimeOf(name: String): String =
        MimeTypeMap.getSingleton().getMimeTypeFromExtension(name.substringAfterLast('.', "").lowercase()) ?: "application/octet-stream"

    private fun childNames(context: Context, tree: Uri): Set<String> = runCatching {
        val children = DocumentsContract.buildChildDocumentsUriUsingTree(tree, DocumentsContract.getTreeDocumentId(tree))
        context.contentResolver.query(children, arrayOf(DocumentsContract.Document.COLUMN_DISPLAY_NAME), null, null, null)?.use { cursor ->
            generateSequence { if (cursor.moveToNext()) cursor.getString(0).orEmpty() else null }.map { it.lowercase() }.toSet()
        }
    }.getOrNull().orEmpty()

    private fun freeName(name: String, taken: Set<String>): String {
        var free = name
        var n = 2
        while (free.lowercase() in taken) free = "$name (${n++})"
        return free
    }
}
