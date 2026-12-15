import { bridge, call, onAndroid } from '../io/android';
import type { Commands } from './commands';
import { openDockPane, registerDockPane } from './dock-panes';
import { el, patchList, q, setDisabled, setHidden, setText } from './dom';
import { onLanguage, t } from './i18n';
import { toast } from './toast';

export const ANDROID_PANE = 'android-agents';

interface TermuxAgent { id: string; program: string; label: string }
interface TermuxAnswer { installed: boolean; permitted: boolean; answered: boolean; agents: TermuxAgent[]; steps: string[]; note: string }

const SAID: Record<string, () => string> = {
  'Allow this app to run commands in Termux (Android settings, Apps, this app, Permissions, Additional permissions, Run commands in Termux environment).':
    () => t('Allow this app to run commands in Termux (Android settings, Apps, this app, Permissions, Additional permissions, Run commands in Termux environment).'),
  'In Termux, add the line allow-external-apps=true to ~/.termux/termux.properties, then run termux-reload-settings.':
    () => t('In Termux, add the line allow-external-apps=true to ~/.termux/termux.properties, then run termux-reload-settings.'),
  'Termux is not installed.': () => t('Termux is not installed.'),
  'This app may not run commands in Termux yet.': () => t('This app may not run commands in Termux yet.'),
  'Termux did not answer: allow-external-apps may not be set.': () => t('Termux did not answer: allow-external-apps may not be set.'),
  'Termux did not run the command.': () => t('Termux did not run the command.'),
  'Termux refused the command: allow-external-apps is not set.': () => t('Termux refused the command: allow-external-apps is not set.'),
};
const said = (text: string): string => SAID[text]?.() ?? text;

function build(host: HTMLElement, commands: Commands): void {
  const pane = el(`<div class="ft-android">
<p class="cv-note ft-android-lead"></p>
<div class="ft-android-actions"><button class="cv-btn" type="button" data-act="allow"></button><button class="cv-btn" type="button" data-act="check"></button><button class="cv-btn" type="button" data-cmd-run="providers-open"></button><button class="cv-btn" type="button" data-cmd-run="ollama-provider"></button></div>
<ol class="ft-android-steps"></ol>
<p class="cv-note ft-android-state" role="status"></p>
<div class="ft-android-list" role="list"></div>
</div>`);
  const lead = q(pane, '.ft-android-lead');
  const allowBtn = q<HTMLButtonElement>(pane, '[data-act="allow"]');
  const checkBtn = q<HTMLButtonElement>(pane, '[data-act="check"]');
  const steps = q(pane, '.ft-android-steps');
  const note = q(pane, '.ft-android-state');
  const list = q(pane, '.ft-android-list');
  let last: TermuxAnswer | null = null;
  const label = (): void => {
    setText(lead, t('Claude Code, Codex, OpenCode and Grok Build run on this device inside Termux. Substrate lists the ones Termux has and starts them there. Ollama is reached by its address, and API agents use your providers.'));
    setText(allowBtn, t('Allow Termux commands'));
    setText(checkBtn, t('Check Termux'));
    for (const b of Array.from(pane.querySelectorAll<HTMLButtonElement>('[data-cmd-run]'))) {
      const cmd = commands.get(b.dataset.cmdRun ?? '');
      if (cmd) setText(b, t(commands.label(cmd)).replace(/\.\.\.$/, ''));
    }
    if (last) show(last);
  };
  const start = async (id: string): Promise<void> => {
    const b = bridge();
    if (!b || !id) return;
    if (await call((tk) => b.termuxRun(tk, id)) !== 'ok') toast(t('Termux did not start it. Check the two setup steps, then try again.'), 'error');
  };
  const show = (a: TermuxAnswer): void => {
    last = a;
    setHidden(allowBtn, !a.installed || a.permitted);
    patchList(list, a.agents, {
      key: (x) => x.id,
      create: (x) => {
        const row = el(`<div class="ft-android-row" role="listitem"><span></span><button class="cv-btn cv-btn-primary" type="button"></button></div>`);
        q(row, 'button').addEventListener('click', () => { void start(row.dataset.key ?? ''); });
        setText(q(row, 'span'), x.label);
        setText(q(row, 'button'), t('Start'));
        return row;
      },
      update: (row, x) => { setText(q(row, 'span'), x.label); setText(q(row, 'button'), t('Start')); },
    });
    patchList(steps, a.steps.map((s, i) => ({ s, i })), {
      key: (x) => String(x.i),
      create: (x) => { const li = document.createElement('li'); setText(li, said(x.s)); return li; },
      update: (li, x) => setText(li, said(x.s)),
    });
    setText(note, !a.installed ? t('Termux is not installed. Install it from F-Droid or GitHub, then check again.')
      : a.answered && !a.agents.length ? t('Termux has none of claude, codex, opencode or grok on its PATH yet. Install one inside Termux, then check again.') : said(a.note));
  };
  const check = async (): Promise<void> => {
    const b = bridge();
    if (!b) return;
    setDisabled(checkBtn, true);
    const answer = await call((tk) => b.termuxCheck(tk));
    setDisabled(checkBtn, false);
    try { show(JSON.parse(answer) as TermuxAnswer); } catch { setText(note, t('Termux did not answer.')); }
  };
  allowBtn.addEventListener('click', () => { const b = bridge(); if (b) void call((tk) => b.termuxAllow(tk)).then(() => check()); });
  checkBtn.addEventListener('click', () => { void check(); });
  pane.addEventListener('click', (e) => {
    const id = e.target instanceof Element ? e.target.closest<HTMLElement>('[data-cmd-run]')?.dataset.cmdRun : undefined;
    if (id) commands.run(id);
  });
  host.append(pane);
  label();
  onLanguage(label);
  const b = bridge();
  if (!b) { setText(note, t('Termux did not answer.')); return; }
  try {
    const st = JSON.parse(b.termuxState()) as { installed: boolean; permission: boolean };
    show({ installed: st.installed, permitted: st.permission, answered: false, agents: [], steps: [], note: st.installed ? t('Check Termux to list the agents it has.') : '' });
  } catch { return; }
  void check();
}

export function installAndroidDock(commands: Commands): void {
  if (!onAndroid()) return;
  registerDockPane({ id: ANDROID_PANE, title: 'Agents', icon: 'agent', build: (host) => build(host, commands) });
  commands.add({ id: 'android-agents', label: 'Agents on This Device', run: () => openDockPane(ANDROID_PANE) });
}
