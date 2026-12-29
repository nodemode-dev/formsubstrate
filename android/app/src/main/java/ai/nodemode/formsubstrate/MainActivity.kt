package ai.nodemode.formsubstrate

import android.annotation.SuppressLint
import android.content.ActivityNotFoundException
import android.content.Intent
import android.content.res.Configuration
import android.graphics.Color
import android.hardware.input.InputManager
import android.net.Uri
import android.os.Bundle
import android.util.Log
import android.view.InputDevice
import android.view.View
import android.view.ViewGroup
import android.webkit.CookieManager
import android.webkit.JavascriptInterface
import android.webkit.RenderProcessGoneDetail
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.FileProvider
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.webkit.ScriptHandler
import androidx.webkit.WebViewCompat
import androidx.webkit.WebViewFeature
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.concurrent.Executors

class MainActivity : AppCompatActivity() {
    private lateinit var root: FrameLayout
    private var web: WebView? = null
    private var origin: String? = null
    private var shown = false
    private var loaded = false
    private val incoming = mutableListOf<String>()
    private val io = Executors.newSingleThreadExecutor()
    private var choosing: ValueCallback<Array<Uri>>? = null
    private var saving: Pair<String, File>? = null
    private var savingFolder: Pair<String, File>? = null
    private var form = ""
    private var platform: ScriptHandler? = null
    private var asking: String? = null

    private val allow = registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        asking?.let { done(it, if (granted) "yes" else "") }
        asking = null
    }

    private val devices = object : InputManager.InputDeviceListener {
        override fun onInputDeviceAdded(deviceId: Int) = reform()
        override fun onInputDeviceRemoved(deviceId: Int) = reform()
        override fun onInputDeviceChanged(deviceId: Int) = reform()
    }

    private val chooser = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        val callback = choosing ?: return@registerForActivityResult
        choosing = null
        val data = result.data
        val clips = data?.clipData
        val picked = when {
            result.resultCode != RESULT_OK -> null
            clips != null -> Array(clips.itemCount) { clips.getItemAt(it).uri }
            data?.data != null -> arrayOf(data.data!!)
            else -> null
        }
        callback.onReceiveValue(picked)
    }

    private val saver = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        val (token, file) = saving ?: return@registerForActivityResult
        saving = null
        val uri = result.data?.data
        if (result.resultCode != RESULT_OK || uri == null) {
            done(token, "")
            return@registerForActivityResult
        }
        io.execute {
            val ok = Files.copyOut(this, file, uri)
            val label = Files.displayName(this, uri) ?: file.name
            runOnUiThread { if (ok) done(token, label) else saveFailed(token, label) }
        }
    }

    private val folderSaver = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        val (token, folder) = savingFolder ?: return@registerForActivityResult
        savingFolder = null
        val tree = result.data?.data
        if (result.resultCode != RESULT_OK || tree == null) {
            done(token, "")
            return@registerForActivityResult
        }
        io.execute {
            val got = Files.copyTree(this, folder, tree)
            val answer = JSONObject().put("files", got.done).put("of", got.of).put("name", got.name).toString()
            runOnUiThread { done(token, answer) }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        root = FrameLayout(this).apply { setBackgroundColor(Color.BLACK) }
        setContentView(root)
        ViewCompat.setOnApplyWindowInsetsListener(root) { view, insets ->
            val bars = insets.getInsets(WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout() or WindowInsetsCompat.Type.ime())
            view.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            WindowInsetsCompat.CONSUMED
        }
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                val view = web
                if (view != null && view.canGoBack()) view.goBack() else moveTaskToBack(true)
            }
        })
        take(intent)
        if (!WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
            say(getString(R.string.webview_old))
            return
        }
        begin()
    }

    private fun begin() {
        root.removeAllViews()
        val engine = (application as FormsubstrateApp).engine
        engine.whenReady { result ->
            result.onSuccess { address ->
                engine.windowScript { kept -> if (!isDestroyed && web == null) open(address, kept) }
            }.onFailure {
                if (!isDestroyed) say(if (it is SecretKeyError) it.message.orEmpty() else getString(R.string.engine_failed, it.message ?: it.javaClass.simpleName), ::begin)
            }
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        take(intent)
    }

    override fun onConfigurationChanged(newConfig: Configuration) {
        super.onConfigurationChanged(newConfig)
        reform()
    }

    override fun onStart() {
        super.onStart()
        (getSystemService(INPUT_SERVICE) as InputManager).registerInputDeviceListener(devices, null)
        web?.onResume()
        reform()
    }

    override fun onResume() {
        super.onResume()
        web?.evaluateJavascript("window.dispatchEvent(new CustomEvent('form-resume'));", null)
    }

    override fun onStop() {
        web?.onPause()
        (getSystemService(INPUT_SERVICE) as InputManager).unregisterInputDeviceListener(devices)
        super.onStop()
    }

    // A pen screen can list itself as a mouse too, so whatever is also a screen or a pen does not count.
    private fun pointer(): Boolean = InputDevice.getDeviceIds().any { id ->
        InputDevice.getDevice(id)?.let {
            !it.isVirtual && (it.supportsSource(InputDevice.SOURCE_TOUCHPAD) ||
                it.supportsSource(InputDevice.SOURCE_MOUSE) && !it.supportsSource(InputDevice.SOURCE_TOUCHSCREEN) && !it.supportsSource(InputDevice.SOURCE_STYLUS))
        } == true
    }

    private fun formFactor(): String {
        val wide = resources.configuration.screenWidthDp
        return when {
            wide >= 1024 && pointer() -> "desktop"
            wide >= 600 -> "tablet"
            else -> "phone"
        }
    }

    private fun keyboard(): Boolean = resources.configuration.keyboard == Configuration.KEYBOARD_QWERTY &&
        resources.configuration.hardKeyboardHidden != Configuration.HARDKEYBOARDHIDDEN_YES

    private fun platformScript(): String =
        "window.__FORM_PLATFORM__ = Object.freeze({os: \"android\", form: \"${formFactor()}\", keyboard: ${keyboard()}});"

    private fun reform() {
        val now = platformScript()
        if (now == form) return
        form = now
        val view = web ?: return
        val here = origin ?: return
        platform?.remove()
        platform = WebViewCompat.addDocumentStartJavaScript(view, now, setOf(here))
        view.evaluateJavascript("${now}window.dispatchEvent(new CustomEvent('form-platform'));", null)
    }

    override fun onDestroy() {
        web?.let {
            root.removeView(it)
            it.destroy()
        }
        web = null
        super.onDestroy()
    }

    private fun say(text: String, retry: (() -> Unit)? = null) {
        root.removeAllViews()
        val page = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(48, 48, 48, 48)
        }
        page.addView(TextView(this).apply {
            setTextColor(Color.rgb(237, 237, 237))
            textSize = 16f
            setTextIsSelectable(true)
            this.text = text
        })
        if (retry != null) page.addView(
            Button(this).apply {
                setText(R.string.try_again)
                isAllCaps = false
                setOnClickListener { retry() }
            },
            LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT).apply { topMargin = 48 },
        )
        root.addView(ScrollView(this).apply { addView(page) })
    }

    private fun take(intent: Intent?) {
        if (intent == null) return
        val uri: Uri = when (intent.action) {
            Intent.ACTION_VIEW -> intent.data
            Intent.ACTION_SEND -> intent.getParcelableExtra(Intent.EXTRA_STREAM, Uri::class.java)
            else -> null
        } ?: return
        val mime = intent.type
        intent.action = Intent.ACTION_MAIN
        io.execute {
            val brought = runCatching { Files.bringIn(this, uri, mime) }
            runOnUiThread {
                val file = brought.getOrNull()
                when {
                    brought.exceptionOrNull() is Files.TooBig -> Toast.makeText(this, R.string.open_too_big, Toast.LENGTH_LONG).show()
                    file == null -> Toast.makeText(this, R.string.open_failed, Toast.LENGTH_LONG).show()
                    loaded -> hand(listOf(file.path))
                    else -> incoming.add(file.path)
                }
            }
        }
    }

    private fun hand(paths: List<String>) {
        val list = JSONArray(paths).toString()
        web?.evaluateJavascript("(function f(n){if(window.__formsubstrateOpen)window.__formsubstrateOpen($list);else if(n<60)setTimeout(function(){f(n+1)},250)})(0)", null)
    }

    @SuppressLint("SetJavaScriptEnabled")
    private fun open(address: Engine.Address, kept: String) {
        origin = address.origin
        val view = WebView(this)
        web = view
        view.setBackgroundColor(Color.BLACK)
        view.visibility = View.INVISIBLE
        view.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            allowFileAccess = false
            allowContentAccess = true
            setSupportMultipleWindows(false)
            setSupportZoom(false)
            builtInZoomControls = false
            displayZoomControls = false
            textZoom = 100
            mediaPlaybackRequiresUserGesture = true
            userAgentString = "$userAgentString FormSubstrate-Android/${BuildConfig.VERSION_NAME}"
        }
        if (kept.isNotEmpty()) WebViewCompat.addDocumentStartJavaScript(view, kept, setOf(address.origin))
        WebViewCompat.addDocumentStartJavaScript(view, "window.__FORMSUBSTRATE_WINDOW_KEY = ${JSONObject.quote(address.key)};", setOf(address.origin))
        form = platformScript()
        platform = WebViewCompat.addDocumentStartJavaScript(view, form, setOf(address.origin))
        view.addJavascriptInterface(Bridge(), "FormsubstrateAndroid")
        view.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                if (ours(request.url)) return false
                runCatching { startActivity(Intent(Intent.ACTION_VIEW, request.url).addCategory(Intent.CATEGORY_BROWSABLE)) }
                return true
            }

            override fun onPageFinished(view: WebView, url: String?) {
                if (!ours(Uri.parse(url ?: ""))) return
                loaded = true
                if (!shown) {
                    shown = true
                    view.visibility = View.VISIBLE
                }
                if (incoming.isNotEmpty()) {
                    hand(incoming.toList())
                    incoming.clear()
                }
            }

            override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail): Boolean {
                root.removeView(view)
                view.destroy()
                web = null
                loaded = false
                shown = false
                recreate()
                return true
            }
        }
        view.webChromeClient = object : WebChromeClient() {
            override fun onShowFileChooser(view: WebView, callback: ValueCallback<Array<Uri>>, params: FileChooserParams): Boolean {
                choosing?.onReceiveValue(null)
                choosing = callback
                val types = params.acceptTypes.flatMap { it.split(',') }.map { it.trim() }.filter { it.contains('/') }
                val pick = Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).apply {
                    type = types.singleOrNull() ?: "*/*"
                    if (types.size > 1) putExtra(Intent.EXTRA_MIME_TYPES, types.toTypedArray())
                    putExtra(Intent.EXTRA_ALLOW_MULTIPLE, params.mode == FileChooserParams.MODE_OPEN_MULTIPLE)
                }
                return try {
                    chooser.launch(pick)
                    true
                } catch (_: ActivityNotFoundException) {
                    choosing = null
                    false
                }
            }
        }
        view.setDownloadListener { _, _, _, mime, _ ->
            Log.w("FormSubstrate", "a download nobody handles: $mime")
            Toast.makeText(this, R.string.download_unhandled, Toast.LENGTH_LONG).show()
        }
        root.addView(view, FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
        CookieManager.getInstance().setCookie(address.origin, "formsubstrate-window=${address.key}; HttpOnly; SameSite=Strict; Path=/") {
            if (web === view) view.loadUrl(address.origin + "/")
        }
    }

    private fun ours(uri: Uri): Boolean {
        val here = origin?.let { Uri.parse(it) } ?: return false
        return uri.scheme == "http" && uri.host == here.host && uri.port == here.port
    }

    private fun done(token: String, label: String) {
        web?.evaluateJavascript("window.__formsubstrateAndroidDone && window.__formsubstrateAndroidDone(${JSONObject.quote(token)}, ${JSONObject.quote(label)})", null)
    }

    private fun onOurs(token: String, action: () -> Unit) {
        runOnUiThread {
            val view = web
            if (view == null || !ours(Uri.parse(view.url ?: ""))) {
                done(token, "")
                return@runOnUiThread
            }
            action()
        }
    }

    private fun onPage(token: String, path: String, name: String, action: (File) -> Unit) = onOurs(token) {
        val file = Files.inside(this, path)
        if (file == null) saveFailed(token, name) else action(file)
    }

    private fun saveFailed(token: String, name: String) {
        Toast.makeText(this, getString(R.string.save_failed, name), Toast.LENGTH_LONG).show()
        done(token, "")
    }

    inner class Bridge {
        @JavascriptInterface
        fun save(token: String, path: String, name: String, mime: String) = onPage(token, path, name) { file ->
            saving?.let { done(it.first, "") }
            saving = token to file
            // Android appends an ending when the type does not match the name's own, so the type follows the name.
            val ask = Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                .setType(Files.mimeOf(name))
                .putExtra(Intent.EXTRA_TITLE, name)
            try {
                saver.launch(ask)
            } catch (_: ActivityNotFoundException) {
                saving = null
                saveFailed(token, name)
            }
        }

        @JavascriptInterface
        fun saveFolder(token: String, path: String) = onOurs(token) {
            val folder = Files.insideFolder(this@MainActivity, path)
            if (folder == null) {
                saveFailed(token, File(path).name)
                return@onOurs
            }
            savingFolder?.let { done(it.first, "") }
            savingFolder = token to folder
            try {
                folderSaver.launch(Intent(Intent.ACTION_OPEN_DOCUMENT_TREE))
            } catch (_: ActivityNotFoundException) {
                savingFolder = null
                saveFailed(token, folder.name)
            }
        }

        @JavascriptInterface
        fun share(token: String, path: String, name: String, mime: String) = onPage(token, path, name) { file ->
            io.execute {
                val ready = Files.toShare(this@MainActivity, file)
                runOnUiThread {
                    val sent = ready != null && runCatching {
                        val uri = FileProvider.getUriForFile(this@MainActivity, "$packageName.files", ready)
                        val send = Intent(Intent.ACTION_SEND).setType(mime.ifBlank { Files.mimeOf(name) })
                            .putExtra(Intent.EXTRA_STREAM, uri)
                            .putExtra(Intent.EXTRA_TITLE, name)
                            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                        startActivity(Intent.createChooser(send, getString(R.string.share_title)))
                    }.isSuccess
                    done(token, if (sent) name else "")
                }
            }
        }

        @JavascriptInterface
        fun termuxState(): String {
            val installed = Termux.installed(this@MainActivity)
            return JSONObject().put("installed", installed).put("permission", installed && Termux.permitted(this@MainActivity)).toString()
        }

        @JavascriptInterface
        fun termuxAllow(token: String) = onOurs(token) {
            asking?.let { done(it, "") }
            asking = token
            allow.launch(Termux.PERMISSION)
        }

        @JavascriptInterface
        fun termuxCheck(token: String) = onOurs(token) {
            Termux.probe(this@MainActivity) { state -> done(token, state.json()) }
        }

        @JavascriptInterface
        fun termuxRun(token: String, id: String) = onOurs(token) {
            val agent = Termux.AGENTS.firstOrNull { it.id == id }
            done(token, if (agent != null && Termux.start(this@MainActivity, agent.id)) "ok" else "")
        }
    }
}
