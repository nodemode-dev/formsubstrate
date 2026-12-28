export interface AndroidBridge {
  save(token: string, path: string, name: string, mime: string): void;
  saveFolder(token: string, path: string): void;
  share(token: string, path: string, name: string, mime: string): void;
  termuxState(): string;
  termuxAllow(token: string): void;
  termuxCheck(token: string): void;
  termuxRun(token: string, id: string): void;
}

export interface FormPlatform { os: string; form: 'desktop' | 'tablet' | 'phone' }

declare global {
  interface Window {
    __FORM_PLATFORM__?: FormPlatform;
    __FORMSUBSTRATE_WINDOW_KEY?: string;
    FormsubstrateAndroid?: AndroidBridge;
    __formsubstrateOpen?: (paths: string[]) => void;
    __formsubstrateAndroidDone?: (token: string, label: string) => void;
  }
}

export const onAndroid = (): boolean => window.__FORM_PLATFORM__?.os === 'android';

export const bridge = (): AndroidBridge | null => window.FormsubstrateAndroid ?? null;

export function applyPlatform(): void {
  const root = document.documentElement;
  const paint = (): void => {
    const p = window.__FORM_PLATFORM__;
    if (!p || p.os !== 'android') return;
    if (root.getAttribute('data-os') !== 'android') root.setAttribute('data-os', 'android');
    if (root.getAttribute('data-form') !== p.form) root.setAttribute('data-form', p.form);
  };
  paint();
  window.addEventListener('form-platform', () => { paint(); window.dispatchEvent(new Event('resize')); });
}

const waiting = new Map<string, (label: string) => void>();
let serial = 0;

window.__formsubstrateAndroidDone = (token: string, label: string): void => {
  const done = waiting.get(token);
  waiting.delete(token);
  done?.(label);
};

export function call(run: (token: string) => void): Promise<string> {
  const token = `t${++serial}`;
  return new Promise((resolve) => { waiting.set(token, resolve); run(token); });
}

export function takeIncoming(open: (paths: string[]) => void): void {
  window.__formsubstrateOpen = open;
}
