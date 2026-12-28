import { activateAll, idleLoad, settleVisible, startIdle } from './extensions/registry';
import { PATHS_CHANGED, type PathsChanged } from './extensions/files';
import { FILES_WRITTEN, type FilesWritten } from './extensions/search';
import { GIT_CHANGED } from './extensions/git';
import './extensions/lsp';
import './extensions/debug';
import './extensions/formslot';
import './extensions/cogentics';
import './extensions/console';
import './extensions/recipes';
import './extensions/triggers';
import './extensions/approvals';
import './extensions/automation';
import './extensions/manager';
import './extensions/plugins';
import './extensions/tools';
import './extensions/blocks';
import './extensions/collections';
import './extensions/activity';
import './extensions/system';
import './extensions/runs';
import './extensions/welcome';
import { setTerminalHook } from './extensions/sessions';
import { systemStatus } from './io/api';
import { sessionsClient } from './io/sessions';
import { forgetRecent, readFile, recentWorkspaces, writeFile } from './io/workspace';
import { CaptionButtons, isLinuxShell, ownTitleBar, setDesktopTitleBar } from './ui/caption-buttons';
import { onAndroid, takeIncoming } from './io/android';
import { installAndroidDock } from './ui/android-dock';
import { CommandPalette } from './ui/command-palette';
import { comboOf, Commands, type Command } from './ui/commands';
import { brandMark } from './ui/brand';
import { installCloseGuard, leaveApp } from './ui/close-guard';
import { anyDialogOpen, confirmAction, Dialog } from './ui/dialogs';
import { el, mountOnce, q, revealApp, setClass, setDisabled, setHidden, setText, setTitle } from './ui/dom';
import { enhanceAllSelects } from './ui/dropdown';
import { editorFocused, editorWasFocused, trackEditorFocus } from './ui/editor/bridge';
import { EditorHost } from './ui/editor/editor';
import { followDisk } from './ui/editor/follow-disk';
import { preloadPacks } from './ui/editor/languages';
import { lsp } from './ui/editor/lsp';
import { Home } from './ui/home';
import { onLanguage, startLanguage, startPageTranslator, t } from './ui/i18n';
import { icon } from './ui/icons';
import { MenuBar, setMenuStyle, type MenuDef } from './ui/menu';
import { NativeMenus, textFieldFocused, wantsNativeMenus } from './ui/native-menu';
import { installNumberFields } from './ui/number-fields';
import { openFilePrompt, openFolderAt, openFolderPrompt, setFileOpener } from './ui/open-folder';
import { CloneDialog, NewAppDialog } from './ui/new-app-dialog';
import { isTrusted, setTrusted, TRUST_EVENT } from './io/trust';
import { TrustBanner } from './ui/trust-banner';
import { REOPENED_EVENT, reopenLastWorkspace } from './ui/reopen';
import { applyUiFontSize, followSystemTheme, loadPrefs, updatePrefs, type Prefs } from './ui/prefs';
import { readScale, scaleChord, UI_SCALE_EVENT, UI_SCALE_MAX, UI_SCALE_MIN, zoomIn, zoomOut, zoomReset } from './ui/ui-scale';
import { SettingsDialog } from './ui/settings';
import { installSaveCopy } from './ui/save-copy';
import { StatusBar } from './ui/status';
import { Tabs } from './ui/tabs';
import { loadXterm, TerminalDock } from './ui/terminal-dock';
import { THEMES, applyTheme, readChoice, setTheme } from './ui/themes';
import { TitleTools } from './ui/titlebar-tools';
import { toast } from './ui/toast';
import { announceDesktopEntry } from './ui/desktop-entry';
import { installTasks } from './ui/tasks';
import { adoptSavedKeys, KEYS_EVENT } from './io/keybindings';
import { Workbench } from './ui/workbench';
import { installReview } from './ui/review/index';
import { installGraph } from './ui/graph/index';
import { installStudio } from './ui/studio/index';
import './extensions/studio';
import { installPreview, type PreviewApi } from './ui/preview/index';
import { isTextMedia } from './ui/preview/media';
import { workspace as store } from './ui/workspace-store';

const APP = 'Substrate';
const FONT_WAIT_MS = 2500;
const ENGINE_POLL_MS = 15000;
const TEXT_EDITS = new Set(['undo', 'redo', 'cut', 'copy', 'paste', 'select-all']);
const DESKTOP_ONLY = /^(terminal-new|agent-|git-|debug-|lsp-|run-|runs-|tasks-|formslot-|clone-repo$|new-form-app$|minimize$|zoom$)/;
const isTauri = (): boolean => '__TAURI_INTERNALS__' in window;

async function useDesktopTitleBar(on: boolean, done: () => void): Promise<void> {
  try {
    const { invoke } = await import('@tauri-apps/api/core');
    const now = await invoke<{ desktop: boolean }>('titlebar_set', { desktop: on });
    setDesktopTitleBar(now.desktop);
    done();
  } catch (err) {
    toast(err instanceof Error ? err.message : String(err), 'error');
  }
}

const SHELL = `<div class="cv-app">
<header class="cv-titlebar">
<nav class="cv-menubar" aria-label="${t('Main menu')}"></nav>
<div class="cv-tb-doc"></div>
<div class="cv-tb-app">${APP} 2026</div>
<div class="cv-zoom">
<button class="cv-tt-btn" type="button" data-cmd="settings" data-prefs-open aria-haspopup="dialog" aria-expanded="false">${icon('settings', 16)}</button>
</div>
</header>
<div class="cv-main">
<div class="cv-doc-tabs"><div class="cv-brand">${brandMark(18)}</div><div class="cv-tabs"><div class="cv-tab-strip" role="tablist"></div></div></div>
<main class="cv-stage"></main>
</div>
<footer class="cv-status"></footer>
</div>`;

function fontsReady(): Promise<unknown> {
  const wait = new Promise<void>((resolve) => { window.setTimeout(resolve, FONT_WAIT_MS); });
  return Promise.race([document.fonts.ready, wait]);
}

function openProviders(): void {
  void import('./extensions/console/page').then((m) => m.openConsolePage('providers'));
}

async function useOllama(): Promise<void> {
  try {
    const { cogentics } = await import('./io/cogentics');
    const row = (await cogentics.provider()).list.find((r) => r.id === 'ollama');
    await cogentics.setProvider({ provider: 'ollama', base_url: row?.base_url ?? '', model: row?.model ?? '' });
    toast(t('Ollama is the provider for API agents.'), 'info');
    openProviders();
  } catch (err) {
    toast(err instanceof Error ? err.message : String(err), 'error');
  }
}

async function useWindow(run: (w: import('@tauri-apps/api/window').Window) => Promise<unknown>): Promise<void> {
  if (!isTauri()) return;
  try {
    const m = await import('@tauri-apps/api/window');
    await run(m.getCurrentWindow());
  } catch {
    return;
  }
}

export function applyUiPrefs(pr: Prefs): void {
  applyUiFontSize(pr);
  setClass(document.body, 'animations-disabled', !pr.animations);
  setClass(document.body, 'large-tabs', pr.largeTabs);
  setMenuStyle(pr.menuHidden, pr.menuColors);
}

class AboutDialog extends Dialog {
  private readonly version = el('<p class="cv-note"></p>');
  private readonly engine = el('<p class="cv-note"></p>');
  private readonly dataDir = el('<p class="cv-note"></p>');

  constructor() {
    super('About Substrate', 380);
    const head = el(`<div class="cv-about-head">${brandMark(40)}<span class="cv-about-name">${APP}</span></div>`);
    this.body.append(head, this.version, this.engine, this.dataDir);
    this.foot.append(this.button('Close', 'primary', () => this.close()));
  }

  show(): void {
    if (this.isOpen) return;
    this.open();
    void systemStatus().then((s) => {
      setText(this.version, `${t('Version')} ${s.version}`);
      setText(this.engine, `${t('Engine')}: ${s.engine}`);
      setText(this.dataDir, `${t('Data folder')}: ${s.data_dir}`);
    }).catch(() => {
      setText(this.version, t('Engine offline'));
      setText(this.engine, '');
      setText(this.dataDir, '');
    });
  }
}

export async function startApp(): Promise<void> {
  const host = document.getElementById('app');
  if (!host) throw new Error('missing element: #app');
  applyTheme(readChoice());
  applyUiPrefs(loadPrefs());
  followSystemTheme(loadPrefs());
  await startLanguage();
  mountOnce(host, SHELL);
  const root = q(host, '.cv-app');
  const stage = q(root, '.cv-stage');
  const empty = el<HTMLElement>(`<p class="cv-stage-empty cv-note">${t('Open a folder or a Form repository to begin')}</p>`);
  let editor: EditorHost | null = null;
  let preview: PreviewApi | null = null;
  const openText = async (path: string, line?: number, col?: number): Promise<void> => {
    if (!editor || !(await editor.open(path, line, col))) return;
    store.openDoc({ id: path, path, name: path.split('/').pop() || path, modified: editor.isDirty(path) });
  };
  const openInEditor = async (path: string, line?: number, col?: number): Promise<void> => {
    if (!editor) return;
    if (document.documentElement.dataset.form === 'phone') wb.toggleSidebar(false);
    if (!(line !== undefined && isTextMedia(path)) && preview?.openMedia(path)) return;
    await openText(path, line, col);
  };
  const wb = new Workbench(stage, {
    store,
    editor: () => (editor ? { open: openInEditor, revealLine: openInEditor } : null),
    setHint: (s) => status.setHint(s),
    flashError: (s) => status.flashError(s),
  });
  wb.editorArea.append(empty);

  const commands = new Commands();
  const views = installReview(store, commands, wb.editorArea, wb.editorHost);
  installGraph(store, commands, views, (path) => { void openInEditor(path); });
  installStudio(store, commands, views);
  const later = new Set<string>();
  const soon = (cmd: Command): Command => { later.add(cmd.id); return { ...cmd, enabled: () => false }; };
  const android = onAndroid();
  commands.blocked = (cmd) => (later.has(cmd.id) ? t('Not available yet') : android && DESKTOP_ONLY.test(cmd.id) ? t('Not available on Android') : '');
  installAndroidDock(commands);
  installSaveCopy({ store, commands, unsaved: (path) => editor?.unsavedText(path) ?? null });
  const dock = new TerminalDock(root, commands);

  let lastField: HTMLElement | null = null;
  trackEditorFocus();
  document.addEventListener('focusin', (e) => { if (textFieldFocused() && e.target instanceof HTMLElement && !editorFocused()) lastField = e.target; }, true);
  const usable = (): boolean => !!lastField?.isConnected && lastField.getClientRects().length > 0;
  const editorOn = (): boolean => !!editor?.hasDoc && (editorFocused() || editorWasFocused());
  const editable = (): boolean => editorOn() || (textFieldFocused() && !editorFocused()) || usable();
  const editAction = (id: string): void => {
    if (editorOn()) { editor?.edit(id); return; }
    if (!textFieldFocused() && usable()) lastField?.focus();
    if (!textFieldFocused()) return;
    const fallback = (): void => { document.execCommand(id === 'select-all' ? 'selectAll' : id); };
    if (isTauri()) void import('@tauri-apps/api/core').then((m) => m.invoke('text_edit', { action: id })).catch(fallback);
    else fallback();
  };
  const edit = (id: string, label: string, keys: string[]): Command => ({ id, label, keys, enabled: editable, run: () => editAction(id) });

  const requestClose = async (id: string): Promise<void> => {
    const doc = store.docs.find((d) => d.id === id);
    if (!doc) return;
    if (doc.modified && !(await confirmAction('Close without saving', `${doc.name} ${t('has unsaved changes.')}`, 'Close', true))) return;
    editor?.close(id);
    store.closeDoc(id);
  };
  const stepTab = (by: number): void => {
    const docs = store.docs, at = docs.findIndex((d) => d.id === store.active?.id);
    if (docs.length > 1 && at >= 0) store.setActive(docs[(at + by + docs.length) % docs.length].id);
  };
  const toggleTheme = (): void => { setTheme(THEMES[readChoice().theme]?.light ? loadPrefs().themeDark : 'light'); };

  const about = new AboutDialog();
  const settings = new SettingsDialog({ commands, onPrefs: (p) => { applyUiPrefs(p); followSystemTheme(p); editor?.setOptions({ fontSize: p.editorFontSize, tabSize: p.editorTabSize, wordWrap: p.editorWordWrap }); views.setOptions({ fontSize: p.editorFontSize, tabSize: p.editorTabSize, wordWrap: p.editorWordWrap }); dock.refreshFont(); home.syncPrefs(); } });
  const palette = new CommandPalette(commands, () => menus);
  palette.onOpenSymbol = (path, line, col) => { wb.revealLine(path, line, col); };
  palette.onOpenFile = (path, line, col) => { if (line) wb.revealLine(path, line, col || 1); else wb.openEditorTab(path); };
  let cloneDialog: CloneDialog | null = null;
  let newAppDialog: NewAppDialog | null = null;
  let captionButtons: CaptionButtons;

  commands.add(
    { id: 'open-folder', label: 'Open Folder...', keys: ['Mod+O'], run: () => { void openFolderPrompt(); } },
    { id: 'open-file', label: 'Open File...', keys: ['Shift+Mod+O'], run: () => { void openFilePrompt(); } },
    { id: 'workspace-trust', label: 'Trust This Workspace', enabled: () => !!store.workspace, checked: () => isTrusted(store.workspace?.path), run: () => {
      const path = store.workspace?.path;
      if (path) setTrusted(path, !isTrusted(path));
    } },
    { id: 'open-recent', label: 'Open Recent', run: () => home.show('recent') },
    { id: 'home-toggle', label: 'Home', run: () => home.toggle() },
    { id: 'home-back', label: 'Back', keys: ['Escape'], enabled: () => home.isOpen && !!store.workspace && !textFieldFocused(), run: () => home.hide() },
    { id: 'clone-repo', label: 'Clone Repo...', mutates: true, run: () => { (cloneDialog ??= new CloneDialog()).show(); } },
    { id: 'new-form-app', label: 'New Form App', mutates: true, run: () => { (newAppDialog ??= new NewAppDialog()).show(); } },
    { id: 'save', label: 'Save', keys: ['Mod+S'], enabled: () => !!store.active, run: () => { if (!views.save()) void editor?.save(); } },
    { id: 'save-all', label: 'Save All', keys: ['Alt+Mod+S'], enabled: () => store.docs.some((d) => d.modified), run: () => { void editor?.saveAll(); views.saveAll(); } },
    { id: 'close-tab', label: 'Close Tab', keys: ['Mod+W'], enabled: () => !!store.active, run: () => { if (store.active) void requestClose(store.active.id); } },
    { id: 'settings', label: 'Preferences...', keys: ['Mod+,'], run: () => settings.open() },
    { id: 'quit', label: 'Quit', run: () => { void (async () => {
      if (store.docs.some((d) => d.modified) && !(await confirmAction('Quit without saving', t('Some files have unsaved changes.'), 'Quit', true))) return;
      await leaveApp();
    })(); } },
    edit('undo', 'Undo', ['Mod+Z']),
    edit('redo', 'Redo', ['Shift+Mod+Z']),
    edit('cut', 'Cut', ['Mod+X']),
    edit('copy', 'Copy', ['Mod+C']),
    edit('paste', 'Paste', ['Mod+V']),
    edit('select-all', 'Select All', ['Mod+A']),
    { id: 'find', label: 'Find...', keys: ['Mod+F'], enabled: () => !!store.active && (!views.showing || views.searchable), run: () => { if (!views.find()) editor?.find(); } },
    { id: 'select-next', label: 'Add Next Occurrence', keys: ['Mod+D'], enabled: () => !!store.active && (!views.showing || views.searchable), run: () => { if (!views.selectNext()) editor?.selectNext(); } },
    { id: 'select-all-occurrences', label: 'Select All Occurrences', keys: ['Shift+Mod+L'], enabled: () => !!store.active && (!views.showing || views.searchable), run: () => { if (!views.selectAllOccurrences()) editor?.selectAllOccurrences(); } },
    { id: 'toggle-word-wrap', label: 'Word Wrap', keys: ['Alt+Z'], checked: () => loadPrefs().editorWordWrap, run: () => {
      const p = updatePrefs({ editorWordWrap: !loadPrefs().editorWordWrap });
      editor?.setOptions({ wordWrap: p.editorWordWrap });
      views.setOptions({ wordWrap: p.editorWordWrap });
      status.setHint(t(p.editorWordWrap ? 'Word wrap on' : 'Word wrap off'));
    } },
    { id: 'command-palette', label: 'Command Palette...', keys: ['Shift+Mod+P', 'Mod+K'], run: () => palette.show() },
    { id: 'toggle-theme', label: 'Toggle Light or Dark', run: toggleTheme },
    { id: 'desktop-titlebar', label: "Use the Desktop's Titlebar", enabled: isLinuxShell, checked: () => isLinuxShell() && !captionButtons.active, run: () => { void useDesktopTitleBar(captionButtons.active, () => captionButtons.sync()); } },
    { id: 'zoom-in', label: 'Zoom In', keys: ['Mod+='], enabled: () => readScale() < UI_SCALE_MAX, run: () => { void zoomIn(); } },
    { id: 'zoom-out', label: 'Zoom Out', keys: ['Mod+-'], enabled: () => readScale() > UI_SCALE_MIN, run: () => { void zoomOut(); } },
    { id: 'zoom-reset', label: 'Actual Size', keys: ['Mod+0'], enabled: () => readScale() !== 1, run: () => { void zoomReset(); } },
    { id: 'go-to-file', label: 'Go to File...', keys: ['Mod+P'], run: () => palette.show('', true) },
    { id: 'go-to-symbol', label: 'Go to Symbol in File...', keys: ['Alt+Mod+O'], enabled: () => !!store.active, run: () => palette.show('@') },
    { id: 'go-to-symbol-workspace', label: 'Go to Symbol in Workspace...', keys: ['Mod+T'], enabled: () => !!store.workspace, run: () => palette.show('#') },
    { id: 'next-tab', label: 'Next Tab', keys: ['Alt+Mod+Right'], enabled: () => store.docs.length > 1, run: () => stepTab(1) },
    { id: 'previous-tab', label: 'Previous Tab', keys: ['Alt+Mod+Left'], enabled: () => store.docs.length > 1, run: () => stepTab(-1) },
    { id: 'terminal-toggle', label: 'Toggle Terminal', keys: ['Mod+J'], checked: () => dock.isOpen, run: () => dock.toggle() },
    { id: 'terminal-new', label: 'New Terminal', run: () => { void dock.create('shell'); } },
    { id: 'terminal-new-claude', label: 'New Claude Code Terminal', run: () => { void dock.create('claude'); } },
    { id: 'terminal-new-codex', label: 'New Codex Terminal', run: () => { void dock.create('codex'); } },
    { id: 'terminal-new-cursor', label: 'New Cursor Terminal', run: () => { void dock.create('cursor'); } },
    { id: 'terminal-new-antigravity', label: 'New Antigravity Terminal', run: () => { void dock.create('antigravity'); } },
    { id: 'terminal-new-grok', label: 'New Grok Build Terminal', run: () => { void dock.create('grok'); } },
    { id: 'terminal-new-opencode', label: 'New OpenCode Terminal', run: () => { void dock.create('opencode'); } },
    { id: 'terminal-new-ollama', label: 'New Ollama Terminal', run: () => { void dock.create('ollama'); } },
    { id: 'agent-install-claude', label: 'Install Claude Code', run: () => { void dock.install('claude'); } },
    { id: 'agent-install-codex', label: 'Install Codex', run: () => { void dock.install('codex'); } },
    { id: 'agent-install-cursor', label: 'Install Cursor', run: () => { void dock.install('cursor'); } },
    { id: 'agent-install-antigravity', label: 'Install Antigravity', run: () => { void dock.install('antigravity'); } },
    { id: 'agent-install-grok', label: 'Install Grok Build', run: () => { void dock.install('grok'); } },
    { id: 'agent-install-opencode', label: 'Install OpenCode', run: () => { void dock.install('opencode'); } },
    { id: 'agent-install-ollama', label: 'Install Ollama', run: () => { void dock.install('ollama'); } },
    { id: 'providers-open', label: 'Providers...', run: () => { openProviders(); } },
    { id: 'ollama-provider', label: 'Use Ollama for API Agents', run: () => { void useOllama(); } },
    { id: 'minimize', label: 'Minimize', keys: ['Mod+M'], enabled: isTauri, run: () => { void useWindow((w) => w.minimize()); } },
    { id: 'zoom', label: 'Zoom', enabled: isTauri, run: () => { void useWindow((w) => w.toggleMaximize()); } },
    soon({ id: 'help', label: 'Help', keys: ['F1'], run: () => undefined }),
    { id: 'about', label: 'About Substrate', run: () => about.show() },
    soon({ id: 'report-issue', label: 'Report an Issue...', run: () => undefined }),
    { id: 'toggle-sidebar', label: 'Toggle Side Bar', keys: ['Mod+B'], run: () => wb.toggleSidebar() },
    { id: 'toggle-right-panel', label: 'Toggle Right Panel', keys: ['Alt+Mod+B'], checked: () => wb.rightVisible, run: () => wb.toggleRight() },
    { id: 'toggle-split', label: 'Toggle Editor Split', keys: ['Alt+Mod+\\'], checked: () => wb.splitVisible, run: () => wb.toggleSplit() },
    { id: 'focus-files', label: 'Focus Files', keys: ['Shift+Mod+E'], run: () => wb.showPanel('files', true) },
    { id: 'focus-search', label: 'Focus Search', run: () => wb.showPanel('search', true) },
  );
  activateAll({ store, commands }, wb);
  installTasks({ store, commands, reveal: (id) => { void dock.reveal(id); }, openFile: (path) => { wb.openEditorTab(path); } });
  const keysReady = adoptSavedKeys(commands);

  const menus: MenuDef[] = [
    { label: 'File', items: ['open-folder', 'open-file', 'open-recent', 'clone-repo', 'new-form-app', '-', 'save', 'save-all', ...(commands.get('save-copy') ? ['save-copy'] : []), '-', 'close-tab', '-', 'workspace-trust', 'settings', '-', 'quit'] },
    { label: 'Edit', items: ['undo', 'redo', '-', 'cut', 'copy', 'paste', '-', 'select-all', '-', 'find', 'search-in-files'] },
    { label: 'Selection', items: ['select-all', '-', 'select-next', 'select-all-occurrences'] },
    { label: 'View', items: ['home-toggle', 'command-palette', '-', 'toggle-sidebar', 'toggle-right-panel', 'toggle-split', 'focus-files', 'focus-search', 'view-graph', 'view-studio', 'studio-new', '-', 'toggle-word-wrap', '-', 'md-preview-toggle', 'md-preview-side', '-', 'toggle-theme', 'desktop-titlebar', '-', 'zoom-in', 'zoom-out', 'zoom-reset'] },
    { label: 'Go', items: ['go-to-file', 'go-to-symbol', 'go-to-symbol-workspace', '-', 'lsp-definition', 'lsp-references', 'lsp-rename', 'lsp-format', '-', 'lsp-outline', 'lsp-problems', 'lsp-servers', 'lsp-restart', '-', 'next-tab', 'previous-tab'] },
    { label: 'Run', items: ['debug-start', 'debug-stop', '-', 'debug-step-over', 'debug-step-into', 'debug-step-out', '-', 'debug-toggle-breakpoint', 'debug-focus', '-', 'run-task', 'run-build-task', 'run-stop', 'tasks-configure'] },
    { label: 'Terminal', items: ['terminal-toggle', '-', 'terminal-new-claude', 'terminal-new', '-', 'terminal-new-codex', 'terminal-new-cursor', 'terminal-new-antigravity', 'terminal-new-grok', 'terminal-new-opencode', 'terminal-new-ollama'] },
    { label: 'Agents', items: ['agent-new', 'agent-sessions', '-', 'providers-open', 'ollama-provider', '-', 'agent-install-claude', 'agent-install-codex', 'agent-install-cursor', 'agent-install-antigravity', 'agent-install-grok', 'agent-install-opencode', 'agent-install-ollama'] },
    { label: 'Git', items: ['git-status', 'git-commit', 'git-commit-all', '-', 'git-snapshot', 'git-review', '-', 'git-push', 'git-sign-push'] },
    { label: 'Window', items: ['minimize', 'zoom'] },
    { label: 'Help', items: ['help', 'welcome', 'system-status', 'about', '-', 'report-issue'] },
  ];

  const home = new Home(stage, store, commands, { recent: recentWorkspaces, openPath: openFolderAt, forget: forgetRecent, openTerminal: (id) => { void dock.reveal(id); } });
  setFileOpener(openInEditor);
  takeIncoming((paths) => { void (async () => {
    for (const path of paths) {
      const folder = path.slice(0, path.lastIndexOf('/'));
      const ws = store.workspace?.path;
      if (folder && (!ws || (path !== ws && !path.startsWith(`${ws}/`)))) await openFolderAt(folder);
      home.hide();
      const root = store.workspace?.path ?? '';
      await openInEditor(path.startsWith(`${root}/`) ? path.slice(root.length + 1) : path.slice(folder.length + 1));
    }
  })().catch((err: unknown) => toast(err instanceof Error ? err.message : String(err), 'error')); });
  new TrustBanner(document.getElementById('overlay-root') ?? stage, store);
  window.addEventListener(TRUST_EVENT, () => { if (commands.get('lsp-restart')) commands.run('lsp-restart'); });
  const syncSessions = (): void => {
    store.setSessions(sessionsClient.summary());
    home.setSessions(sessionsClient.homeList());
  };
  sessionsClient.on('sessions', syncSessions);
  window.setInterval(() => { if (sessionsClient.summary().working > 0) home.setSessions(sessionsClient.homeList()); }, 5000);
  syncSessions();
  setTerminalHook({ openTerminal: (id) => { void dock.reveal(id); } });
  const brand = q(root, '.cv-brand');
  brand.setAttribute('role', 'button');
  brand.tabIndex = 0;
  brand.setAttribute('aria-label', t('Home'));
  brand.title = t('Home');
  brand.addEventListener('click', () => { commands.run('home-toggle'); });
  brand.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    e.preventDefault();
    commands.run('home-toggle');
  });

  new MenuBar(q(root, '.cv-menubar'), commands, menus);
  const titleTools = new TitleTools(q(root, '.cv-titlebar'), commands);
  captionButtons = new CaptionButtons(q(root, '.cv-titlebar'), ownTitleBar);
  new Tabs(q(root, '.cv-tab-strip'), store, (id) => requestClose(id), q(root, '.cv-tb-doc'));
  const status = new StatusBar(q(root, '.cv-status'), store);
  const pr = loadPrefs();
  editor = new EditorHost(wb.editorHost, {
    load: async (path) => { const f = await readFile(path); return { text: f.text, mtime: f.mtime }; },
    save: async (path, text, expectedMtime) => { const f = await writeFile(path, text, expectedMtime); return { mtime: f.mtime }; },
    onDirty: (path, dirty) => store.setModified(path, dirty),
    onStatus: (s) => status.setHint(s),
  });
  editor.setOptions({ fontSize: pr.editorFontSize, tabSize: pr.editorTabSize, wordWrap: pr.editorWordWrap });
  lsp.attach({
    root: () => store.workspace?.path ?? null,
    open: async (path, line, col) => { await openInEditor(path, line, col); return store.docs.some((d) => d.id === path); },
    transact: (path, spec) => editor?.transact(path, spec),
    read: async (path) => { try { return (await readFile(path)).text; } catch { return null; } },
    text: (path) => editor?.textOf(path) ?? null,
    refresh: (path) => editor?.refreshExtensions(path),
    status: (text) => status.flashError(text),
    run: (command) => editor?.runCommand(command) ?? false,
  });
  editor.extensionsFor = lsp.extensionsFor;
  editor.onClosed = (path) => lsp.release(path);
  void import('./ui/ide-link').then(({ installIdeLink }) => installIdeLink({ store, commands, views, open: (p) => openInEditor(p), save: (p) => editor?.save(p) ?? Promise.resolve(false) })).catch((err: unknown) => console.warn('the Claude Code connection did not load', err));
  preview = installPreview({ store, commands, views, area: wb.editorArea, editor, openFile: (p) => { void openInEditor(p); }, openText: (p) => { void openText(p); }, hint: (s) => status.setHint(s) });
  store.on('active', (id) => { if (id && !views.show(id)) editor?.show(id); });
  window.addEventListener(PATHS_CHANGED, (e) => {
    const { from } = (e as CustomEvent<PathsChanged>).detail;
    for (const d of [...store.docs]) {
      if (d.path !== from && !d.path.startsWith(`${from}/`)) continue;
      if (d.modified) { toast(`${d.name}: ${t('kept open with unsaved changes; saving writes it back under its old path.')}`, 'info'); continue; }
      if (d.id === d.path) editor?.close(d.path);
      store.closeDoc(d.id);
    }
  });
  window.addEventListener(FILES_WRITTEN, (e) => {
    const written = new Set((e as CustomEvent<FilesWritten>).detail.paths);
    for (const d of store.docs) if (written.has(d.path) && !d.modified) void editor?.reload(d.path);
  });
  const compareWithDisk = followDisk({ clean: () => editor?.cleanFiles() ?? [], reload: (path) => editor?.reload(path) ?? Promise.resolve(false) });
  window.addEventListener(GIT_CHANGED, (e) => {
    if (!(e as CustomEvent<{ session?: string | null } | null>).detail?.session) compareWithDisk();
  });
  let shownRoot = store.workspace?.path ?? '';
  store.on('workspace', (ws) => {
    const next = ws?.path ?? '';
    if (next === shownRoot) return;
    shownRoot = next;
    for (const d of [...store.docs]) { editor?.close(d.path); store.closeDoc(d.id); }
    lsp.reset();
  });
  window.addEventListener('beforeunload', (e) => { if (store.docs.some((d) => d.modified)) e.preventDefault(); });
  let asking = false;
  void useWindow((w) => w.onCloseRequested(async (e) => {
    if (!store.docs.some((d) => d.modified)) return;
    if (asking) { e.preventDefault(); return; }
    asking = true;
    const leave = await confirmAction('Quit without saving', t('Some files have unsaved changes.'), 'Quit', true);
    asking = false;
    if (!leave) e.preventDefault();
  }));

  await keysReady;
  let native: NativeMenus | null = null;
  if (wantsNativeMenus()) {
    native = new NativeMenus(commands, () => menus);
    void native.build().catch((err: unknown) => console.warn('native menu build failed', err));
    onLanguage(() => { void native?.build().catch((err: unknown) => console.warn('native menu rebuild failed', err)); });
  }

  let chromeFrame = 0;
  const syncChrome = (): void => {
    if (chromeFrame) return;
    chromeFrame = requestAnimationFrame(() => {
      chromeFrame = 0;
      for (const b of Array.from(root.querySelectorAll<HTMLButtonElement>('button[data-cmd]'))) {
        const cmd = commands.get(b.dataset.cmd ?? '');
        if (!cmd) continue;
        setDisabled(b, !commands.enabled(cmd));
        const label = commands.label(cmd).replace(/\.\.\.$/, '');
        const keys = commands.keyLabel(cmd);
        const why = t(commands.why(cmd));
        setTitle(b, why || (keys ? `${t(label)} (${keys})` : t(label)));
        if (b.getAttribute('aria-label') !== t(label)) b.setAttribute('aria-label', t(label));
      }
      setHidden(empty, !!store.workspace || store.docs.length > 0);
      titleTools.sync();
      native?.refresh();
    });
  };
  for (const ev of ['workspace', 'docs', 'active', 'sessions'] as const) store.on(ev, syncChrome);
  commands.onRun = syncChrome;
  window.addEventListener(KEYS_EVENT, () => { syncChrome(); void native?.build().catch((err: unknown) => console.warn('native menu rebuild failed', err)); });
  dock.onChange = syncChrome;
  onLanguage(() => { setText(empty, t('Open a folder or a Form repository to begin')); syncChrome(); });
  syncChrome();

  root.addEventListener('click', (e) => {
    const b = e.target instanceof Element ? e.target.closest<HTMLButtonElement>('button[data-cmd]') : null;
    if (b && root.contains(b) && !b.disabled) commands.run(b.dataset.cmd ?? '');
  });

  document.addEventListener('keydown', (e) => {
    if (e.defaultPrevented || anyDialogOpen()) return;
    const cmd = commands.forEvent(e);
    if (!cmd) { if (!e.repeat && scaleChord(e)) e.preventDefault(); return; }
    if (TEXT_EDITS.has(cmd.id) && (textFieldFocused() || wantsNativeMenus())) return;
    if (!commands.enabled(cmd)) return;
    e.preventDefault();
    if (!e.repeat) commands.run(cmd.id);
  });

  document.addEventListener('nm:ui-settings-changed', () => {
    applyTheme(readChoice());
    applyUiPrefs(loadPrefs());
    syncChrome();
  });
  document.addEventListener(UI_SCALE_EVENT, () => { window.dispatchEvent(new Event('resize')); syncChrome(); });

  const refreshEngine = async (): Promise<void> => {
    try {
      const s = await systemStatus();
      status.setEngine(`Engine ${s.version}${isTauri() ? ' · desktop' : ''}`);
    } catch {
      status.setEngine('Engine offline');
    }
  };
  const engineFirst = refreshEngine();
  window.setInterval(() => { void refreshEngine(); }, ENGINE_POLL_MS);

  if (isTauri()) void installCloseGuard(store);
  installNumberFields();
  enhanceAllSelects();
  startPageTranslator();
  window.addEventListener(REOPENED_EVENT, (e) => { const info = (e as CustomEvent<NonNullable<typeof store.workspace>>).detail; if (info && !store.workspace) store.setWorkspace(info); });
  const [, last] = await Promise.all([fontsReady(), reopenLastWorkspace(), engineFirst]);
  if (last && !store.workspace) store.setWorkspace(last);
  await settleVisible();
  revealApp();
  void announceDesktopEntry();
  for (const chunk of preloadPacks()) idleLoad(chunk);
  idleLoad(() => import('./ui/studio/studio-view'));
  idleLoad(() => import('./ui/review/review-pane'));
  idleLoad(() => import('./ui/review/diff-view'));
  idleLoad(() => import('./ui/graph/graph-view'));
  idleLoad(loadXterm);
  startIdle();
}
