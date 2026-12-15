package ai.nodemode.formsubstrate

import android.app.Application

class FormsubstrateApp : Application() {
    val engine: Engine by lazy { Engine(this) }
}
