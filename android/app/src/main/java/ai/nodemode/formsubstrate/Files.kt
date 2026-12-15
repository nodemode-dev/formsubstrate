package ai.nodemode.formsubstrate

import android.content.ContentResolver
import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream

object Files {
    const val MAX_BYTES = 32L * 1024 * 1024
    private const val NAME_MAX = 120
    private val unsafe = Regex("[^A-Za-z0-9 ._()-]")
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

    fun inside(context: Context, path: String): File? {
        val file = runCatching { File(path).canonicalFile }.getOrNull() ?: return null
        val root = home(context)
        return file.takeIf { it.isFile && it.path.startsWith(root.path + File.separator) }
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
        val given = displayName(context, uri)?.let { unsafe.replace(it, "_").trim('.', ' ') }.orEmpty().take(NAME_MAX)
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
}
