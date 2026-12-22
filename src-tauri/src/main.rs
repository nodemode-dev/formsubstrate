#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::sync::Mutex;

use tauri::{RunEvent, WebviewUrl, WebviewWindowBuilder, WindowEvent};
use tauri::Manager;
use tauri_plugin_dialog::DialogExt;
use tauri_plugin_shell::process::{Command, CommandChild, CommandEvent};
use tauri_plugin_shell::ShellExt;

mod close_guard;
#[cfg(target_os = "linux")]
mod desktop_entry;
mod packaged;
mod reveal;
#[cfg(target_os = "linux")]
mod system_wayland;
mod text_edit;
mod titlebar;
mod traffic_lights;
mod ui_scale;
mod window_state;
mod window_store;
mod window_token;

struct Backend(Mutex<Option<CommandChild>>);

const FALLBACK_SIZE: (f64, f64) = (1323.0, 860.0);
const MIN_SIZE: (f64, f64) = (980.0, 640.0);
const SCREEN_FRACTION: f64 = 0.9;
const DEV_ENGINE: &str = "../backend/formsubstrate_engine.py";
const SHELL_ENV: &str = "FORMSUBSTRATE_SHELL_PID";
const ADDRESS_WAIT: std::time::Duration = std::time::Duration::from_secs(90);
const TAIL_LINES: usize = 12;
const TAIL_WIDTH: usize = 300;
static FAILED: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
static TAIL: Mutex<Vec<String>> = Mutex::new(Vec::new());

#[cfg(target_os = "linux")]
const DESKTOP: desktop_entry::Spec = desktop_entry::Spec {
    id: "ai.nodemode.formsubstrate",
    name: "Substrate",
    comment: "The Form family code and text editor, with agents built in",
    categories: "Development;IDE;TextEditor;",
};

#[cfg(target_os = "linux")]
#[tauri::command]
fn desktop_entry_status(app: tauri::AppHandle, state: tauri::State<'_, desktop_entry::DesktopEntry>) -> desktop_entry::Status {
    desktop_entry::status(&app, &state, &DESKTOP)
}

#[cfg(target_os = "linux")]
#[tauri::command]
fn desktop_entry_set(app: tauri::AppHandle, on: bool) -> Result<desktop_entry::Outcome, String> {
    desktop_entry::set_enabled(&app, &DESKTOP, on)
}

#[cfg(not(target_os = "linux"))]
#[tauri::command]
fn desktop_entry_status() -> serde_json::Value {
    serde_json::json!({ "outcome": "none", "appimage": false, "enabled": false, "path": "" })
}

#[cfg(not(target_os = "linux"))]
#[tauri::command]
fn desktop_entry_set(on: bool) -> serde_json::Value {
    let _ = on;
    serde_json::json!({ "outcome": "none", "appimage": false, "enabled": false, "path": "" })
}

fn keep_lines(text: &str, hidden: &str) {
    let Ok(mut tail) = TAIL.lock() else { return };
    for line in text.lines() {
        let line: String = line.chars().filter(|c| !c.is_control()).take(TAIL_WIDTH).collect();
        if line.trim().is_empty() || (!hidden.is_empty() && line.contains(hidden)) {
            continue;
        }
        tail.push(line);
    }
    let excess = tail.len().saturating_sub(TAIL_LINES);
    tail.drain(..excess);
}

fn kill_backend(handle: &tauri::AppHandle) {
    let state = handle.state::<Backend>();
    let child = state.0.lock().ok().and_then(|mut slot| slot.take());
    if let Some(child) = child {
        #[cfg(unix)]
        {
            let pid = child.pid().to_string();
            let signal = |sig: &str| {
                std::process::Command::new("kill")
                    .args([sig, pid.as_str()])
                    .stdout(std::process::Stdio::null())
                    .stderr(std::process::Stdio::null())
                    .status()
                    .is_ok_and(|s| s.success())
            };
            if signal("-TERM") {
                for _ in 0..30 {
                    std::thread::sleep(std::time::Duration::from_millis(50));
                    if !signal("-0") {
                        return;
                    }
                }
            }
        }
        let _ = child.kill();
    }
}

fn close_splash(handle: &tauri::AppHandle) {
    if let Some(splash) = handle.get_webview_window("splash") {
        let _ = splash.close();
    }
}

fn engine_failed(handle: &tauri::AppHandle) {
    if FAILED.swap(true, std::sync::atomic::Ordering::SeqCst) {
        return;
    }
    if let Some(splash) = handle.get_webview_window("splash") {
        let _ = splash.hide();
    }
    let mut text = String::from("The Substrate engine failed to start. Please relaunch the app.");
    let lines = TAIL.lock().map(|tail| tail.join("\n")).unwrap_or_default();
    if !lines.is_empty() {
        text.push_str("\n\nThe engine's last lines:\n");
        text.push_str(&lines);
    }
    let _ = handle
        .dialog()
        .message(text)
        .title("Substrate")
        .kind(tauri_plugin_dialog::MessageDialogKind::Error)
        .blocking_show();
    close_splash(handle);
    kill_backend(handle);
    handle.exit(1);
}

fn engine_command(handle: &tauri::AppHandle) -> Option<Command> {
    if let Some(program) = packaged::engine_folder() {
        return Some(handle.shell().command(program));
    }
    if cfg!(debug_assertions) {
        let venv = if cfg!(windows) { "../backend/venv/Scripts/python.exe" } else { "../backend/venv/bin/python" };
        let python = if std::path::Path::new(venv).exists() { venv } else { "python3" };
        return Some(handle.shell().command(python).args([DEV_ENGINE]));
    }
    None
}

fn show_first_window(handle: &tauri::AppHandle) {
    let window = handle.get_webview_window("main").or_else(|| handle.get_webview_window("splash"));
    if let Some(window) = window {
        let _ = window.unminimize();
        let _ = window.show();
        let _ = window.set_focus();
    }
}

fn main() {
    #[cfg(target_os = "linux")]
    system_wayland::use_system_wayland();
    reveal::mark_launch();
    let app = tauri::Builder::default()
        .plugin(tauri_plugin_single_instance::init(|handle, _args, _cwd| show_first_window(handle)))
        .manage(window_state::Memory::default())
        .on_window_event(|window, event| {
            if let WindowEvent::CloseRequested { api, .. } = event {
                close_guard::on_close(window, api);
            }
            window_state::track(window, event);
            if window.label() == "main"
                && matches!(event, WindowEvent::Resized(_) | WindowEvent::Focused(_) | WindowEvent::ThemeChanged(_) | WindowEvent::ScaleFactorChanged { .. })
            {
                traffic_lights::place(window);
            }
        })
        .invoke_handler(tauri::generate_handler![
            traffic_lights::set_window_title,
            reveal::app_ready,
            text_edit::text_edit,
            window_token::window_token,
            close_guard::close_guard,
            desktop_entry_status,
            desktop_entry_set,
            ui_scale::ui_scale_get,
            ui_scale::ui_scale_set,
            titlebar::titlebar_get,
            titlebar::titlebar_set,
            window_store::window_store_set
        ])
        .on_page_load(|webview, _payload| {
            if webview.label() != "splash" {
                ui_scale::apply(webview);
            }
        })
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_notification::init())
        .manage(Backend(Mutex::new(None)))
        .manage(close_guard::CloseGuard::default())
        .setup(|app| {
            let handle = app.handle().clone();
            #[cfg(target_os = "linux")]
            {
                app.manage(desktop_entry::DesktopEntry::default());
                desktop_entry::sync(&handle, &DESKTOP);
            }
            reveal::round_splash(&handle);
            let Some(token) = window_token::WindowToken::mint() else {
                tauri::async_runtime::spawn(async move { engine_failed(&handle) });
                return Ok(());
            };
            let secret = token.value().to_string();
            let hidden = secret.clone();
            app.manage(token);
            let spawned = engine_command(&handle)
                .and_then(|engine| {
                    engine
                        .env("FORMSUBSTRATE_PORT", "0")
                        .env(SHELL_ENV, std::process::id().to_string())
                        .env(window_token::ENV, secret)
                        .spawn()
                        .ok()
                });
            let Some((mut rx, child)) = spawned else {
                tauri::async_runtime::spawn(async move { engine_failed(&handle) });
                return Ok(());
            };
            *app.state::<Backend>().0.lock().unwrap() = Some(child);
            let late = handle.clone();
            std::thread::spawn(move || {
                std::thread::sleep(ADDRESS_WAIT);
                if late.get_webview_window("main").is_none() {
                    engine_failed(&late);
                }
            });

            tauri::async_runtime::spawn(async move {
                let pattern = regex::Regex::new(r"http://127\.0\.0\.1:(\d+)").unwrap();
                let mut port: Option<u16> = None;
                while let Some(event) = rx.recv().await {
                    let text = match event {
                        CommandEvent::Stdout(bytes) | CommandEvent::Stderr(bytes) => {
                            String::from_utf8_lossy(&bytes).into_owned()
                        }
                        CommandEvent::Terminated(_) => break,
                        _ => continue,
                    };
                    keep_lines(&text, &hidden);
                    if let Some(found) = pattern.captures(&text).and_then(|c| c[1].parse::<u16>().ok()) {
                        port = Some(found);
                        break;
                    }
                }
                match port {
                    Some(port) => {
                        let url = format!("http://127.0.0.1:{port}");
                        let place = window_state::load(&handle);
                        let (width, height) = if place.width > 0.0 {
                            (place.width, place.height)
                        } else {
                            handle
                                .primary_monitor()
                                .ok()
                                .flatten()
                                .map(|monitor| {
                                    let logical = monitor.size().to_logical::<f64>(monitor.scale_factor());
                                    (logical.width * SCREEN_FRACTION, logical.height * SCREEN_FRACTION)
                                })
                                .unwrap_or(FALLBACK_SIZE)
                        };
                        let builder = WebviewWindowBuilder::new(&handle, "main", WebviewUrl::External(url.parse().unwrap()))
                            .title("Substrate")
                            .initialization_script(window_store::script(&handle, &url))
                            .visible(reveal::BUILD_VISIBLE)
                            .background_color(reveal::BACKGROUND)
                            .inner_size(width, height)
                            .min_inner_size(MIN_SIZE.0, MIN_SIZE.1);
                        let builder = if place.width > 0.0 {
                            builder.position(place.x, place.y)
                        } else {
                            builder.center()
                        };
                        #[cfg(target_os = "macos")]
                        let builder = builder
                            .title_bar_style(tauri::TitleBarStyle::Overlay)
                            .hidden_title(true);
                        #[cfg(not(target_os = "macos"))]
                        let builder = builder
                            .decorations(titlebar::decorated(&handle))
                            .initialization_script(titlebar::script(&handle));
                        let builder = builder.on_page_load(|window, payload| {
                            if matches!(payload.event(), tauri::webview::PageLoadEvent::Finished) {
                                traffic_lights::place(&window.as_ref().window());
                            }
                        });
                        if let Ok(window) = builder.build() {
                            reveal::conceal(&window);
                            traffic_lights::place(&window.as_ref().window());
                            window_state::restore(&window, &place);
                        } else {
                            engine_failed(&handle);
                        }
                    }
                    None => engine_failed(&handle),
                }
            });
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building the Substrate app");

    app.run(|handle, event| match event {
        RunEvent::ExitRequested { api, code: None, .. } => {
            if handle.state::<close_guard::CloseGuard>().should_ask() {
                api.prevent_exit();
                close_guard::ask(handle);
            }
        }
        RunEvent::Exit => {
            window_state::flush(handle);
            kill_backend(handle);
        }
        _ => {}
    });
}
