const BEAT_MS = 20000;
const PONG_MS = 3000;
const LATE_MS = 1000;
const OPEN_MS = 6000;
const RETRY_MIN_MS = 1000;
const RETRY_MAX_MS = 10000;

export function onReturn(fn: () => void): () => void {
  const seen = (): void => { if (document.visibilityState === 'visible') fn(); };
  const names = ['pageshow', 'focus', 'online', 'form-resume'];
  document.addEventListener('visibilitychange', seen);
  document.addEventListener('resume', seen);
  for (const n of names) window.addEventListener(n, seen);
  return () => {
    document.removeEventListener('visibilitychange', seen);
    document.removeEventListener('resume', seen);
    for (const n of names) window.removeEventListener(n, seen);
  };
}

export interface StreamHooks {
  make(): EventSource;
  /** Asks the engine to send { type: 'ping' } down this stream. */
  ask(signal: AbortSignal): Promise<unknown>;
  take(event: Record<string, unknown>): void;
  opened(): void;
}

export class WatchedStream {
  private source: EventSource | null = null;
  private heard = 0;
  private probe = 0;
  private opening = 0;
  private retry = 0;
  private delay = RETRY_MIN_MS;
  private closed = false;
  private readonly beat: number;
  private readonly unbind: () => void;

  constructor(private readonly hooks: StreamHooks) {
    this.beat = window.setInterval(() => { if (document.visibilityState === 'visible') this.check(); }, BEAT_MS);
    this.unbind = onReturn(() => this.check());
    this.open();
  }

  close(): void {
    this.closed = true;
    window.clearInterval(this.beat);
    this.unbind();
    this.forget();
  }

  check(): void {
    if (this.closed) return;
    const src = this.source;
    if (!src || src.readyState === EventSource.CLOSED) { this.renew(); return; }
    if (src.readyState === EventSource.OPEN && !this.probe) this.ping(src);
  }

  private ping(src: EventSource): void {
    const sent = performance.now();
    this.probe = window.setTimeout(() => {
      this.probe = 0;
      if (this.source !== src || this.heard > sent) return;
      if (performance.now() - sent > PONG_MS + LATE_MS) this.ping(src);
      else this.renew();
    }, PONG_MS);
    void this.hooks.ask(AbortSignal.timeout(PONG_MS)).catch(() => undefined);
  }

  private forget(): void {
    window.clearTimeout(this.probe);
    window.clearTimeout(this.opening);
    window.clearTimeout(this.retry);
    this.probe = this.opening = this.retry = 0;
    this.source?.close();
    this.source = null;
  }

  private renew(): void {
    this.delay = RETRY_MIN_MS;
    this.open();
  }

  private lost(): void {
    this.forget();
    this.retry = window.setTimeout(() => this.open(), this.delay);
    this.delay = Math.min(RETRY_MAX_MS, this.delay * 2);
  }

  private open(): void {
    this.forget();
    const src = this.hooks.make();
    this.source = src;
    const wait = (): void => {
      window.clearTimeout(this.opening);
      this.opening = window.setTimeout(() => { if (this.source === src) this.lost(); }, OPEN_MS);
    };
    wait();
    src.onopen = () => {
      if (this.source !== src) return;
      window.clearTimeout(this.opening);
      this.opening = 0;
      this.delay = RETRY_MIN_MS;
      this.heard = performance.now();
      this.hooks.opened();
    };
    src.onerror = () => {
      if (this.source !== src) return;
      if (src.readyState === EventSource.CLOSED) this.lost();
      else wait();
    };
    src.onmessage = (m) => {
      if (this.source !== src) return;
      this.heard = performance.now();
      let event: Record<string, unknown>;
      try { event = JSON.parse(m.data as string) as Record<string, unknown>; } catch { return; }
      if (event.type !== 'ping') this.hooks.take(event);
    };
  }
}
