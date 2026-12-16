import { el, q, setClass, setHidden, setTitle } from './dom';
import { icon } from './icons';

export const wantsCustomTitleBar = (): boolean => '__TAURI_INTERNALS__' in window && !/Mac/.test(navigator.platform);

export const wantsOverlayTitleBar = (): boolean => '__TAURI_INTERNALS__' in window && /Mac/.test(navigator.platform);

export const isLinuxShell = (): boolean => wantsCustomTitleBar() && /Linux/.test(navigator.platform);

type Frame = { __FORMSUBSTRATE_TITLEBAR?: string };

export const ownTitleBar = (): boolean => wantsCustomTitleBar() && (window as unknown as Frame).__FORMSUBSTRATE_TITLEBAR !== 'desktop';

export function setDesktopTitleBar(on: boolean): void {
  (window as unknown as Frame).__FORMSUBSTRATE_TITLEBAR = on ? 'desktop' : 'own';
}

type Win = ReturnType<typeof import('@tauri-apps/api/window').getCurrentWindow>;

const EDGES = ['North', 'South', 'East', 'West', 'NorthEast', 'NorthWest', 'SouthEast', 'SouthWest'] as const;

export class CaptionButtons {
  private readonly box: HTMLElement;
  private readonly edges: HTMLElement;
  private readonly maxIcon: HTMLElement;
  private readonly restoreIcon: HTMLElement;
  private win: Promise<Win> | null = null;
  private on = false;
  private maximized = false;

  constructor(private readonly header: HTMLElement, private readonly wanted: () => boolean) {
    this.box = el(
      '<div class="cv-caption" hidden>' +
      `<button class="cv-caption-btn" type="button" data-cap="min" title="Minimize" aria-label="Minimize">${icon('capMin', 16)}</button>` +
      `<button class="cv-caption-btn" type="button" data-cap="max" title="Maximize" aria-label="Maximize"><span class="cv-cap-max">${icon('capMax', 16)}</span><span class="cv-cap-restore" hidden>${icon('capRestore', 16)}</span></button>` +
      `<button class="cv-caption-btn is-close" type="button" data-cap="close" title="Close" aria-label="Close">${icon('close', 16)}</button></div>`);
    this.edges = el(`<div class="cv-resize-edges" hidden>${EDGES.map((d) => `<div class="cv-resize-edge is-${d.toLowerCase()}" data-edge="${d}"></div>`).join('')}</div>`);
    this.maxIcon = q(this.box, '.cv-cap-max');
    this.restoreIcon = q(this.box, '.cv-cap-restore');
    if (wantsCustomTitleBar()) {
      header.append(this.box);
      document.body.append(this.edges);
    }
    if (wantsOverlayTitleBar()) {
      document.documentElement.classList.add('has-overlay-titlebar');
      for (const n of [header, ...header.querySelectorAll('.cv-tb-doc, .cv-tb-app, .cv-zoom, .cv-title-tools')]) n.setAttribute('data-tauri-drag-region', '');
    }
    this.edges.addEventListener('pointerdown', (e) => {
      const dir = e.target instanceof HTMLElement ? e.target.dataset.edge : undefined;
      if (!dir || e.button !== 0 || this.maximized) return;
      e.preventDefault();
      void this.use((w) => w.startResizeDragging(dir as (typeof EDGES)[number]));
    });
    this.box.addEventListener('click', (e) => {
      const b = e.target instanceof Element ? e.target.closest<HTMLElement>('[data-cap]') : null;
      if (b) void this.act(b.dataset.cap ?? '');
    });
    header.addEventListener('pointerdown', (e) => { if (this.on && e.button === 0 && this.empty(e) && e.detail === 1) void this.use((w) => w.startDragging()); });
    header.addEventListener('dblclick', (e) => { if (this.on && this.empty(e)) void this.act('max'); });
    window.addEventListener('resize', () => { if (this.on) void this.look(); });
    this.sync();
  }

  get active(): boolean { return this.on; }

  sync(): void {
    const want = wantsCustomTitleBar() && this.wanted();
    if (want === this.on) return;
    this.on = want;
    setHidden(this.box, !want);
    setHidden(this.edges, !want);
    setClass(document.documentElement, 'has-caption-buttons', want);
    void this.look();
  }

  private empty(e: Event): boolean {
    const target = e.target;
    return target === this.header || (target instanceof HTMLElement && (target.classList.contains('cv-menubar') || target.classList.contains('cv-zoom')));
  }

  private async use<T>(run: (w: Win) => Promise<T>): Promise<T | undefined> {
    try {
      this.win ??= import('@tauri-apps/api/window').then((m) => m.getCurrentWindow());
      return await run(await this.win);
    } catch { return undefined; }
  }

  private async act(what: string): Promise<void> {
    if (what === 'min') await this.use((w) => w.minimize());
    else if (what === 'max') { await this.use((w) => w.toggleMaximize()); await this.look(); }
    else if (what === 'close') await this.use((w) => w.close());
  }

  private async look(): Promise<void> {
    const now = !!(await this.use((w) => w.isMaximized()));
    if (now === this.maximized && this.box.dataset.shown) return;
    this.maximized = now;
    this.box.dataset.shown = '1';
    setHidden(this.maxIcon, now);
    setHidden(this.restoreIcon, !now);
    const b = q<HTMLElement>(this.box, '[data-cap="max"]');
    setTitle(b, now ? 'Restore' : 'Maximize');
    b.setAttribute('aria-label', now ? 'Restore' : 'Maximize');
  }
}
