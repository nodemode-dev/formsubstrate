import { onAndroid } from '../io/android';
import { FINGER_REACH } from './typing';

const SEAMS = '[role="separator"][aria-orientation]';
const OWN_DRAG = '[role="separator"], canvas, input[type="range"], .cv-st-stage, .cv-scrim, .cv-menu';

interface Near { seam: HTMLElement; upright: boolean; id: number; x: number; y: number; dx: number; dy: number; held: boolean }

function nearest(x: number, y: number): Omit<Near, 'id' | 'held'> | null {
  let best: Omit<Near, 'id' | 'held'> | null = null, least = FINGER_REACH;
  for (const seam of document.querySelectorAll<HTMLElement>(SEAMS)) {
    const r = seam.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) continue;
    const px = Math.min(Math.max(x, r.left), r.right - 1), py = Math.min(Math.max(y, r.top), r.bottom - 1), far = Math.hypot(x - px, y - py);
    if (far > least || !document.elementFromPoint(px, py)?.closest(SEAMS)?.isSameNode(seam)) continue;
    least = far;
    best = { seam, upright: seam.getAttribute('aria-orientation') === 'vertical', x, y, dx: px - x, dy: py - y };
  }
  return best;
}

export function fingerSeams(): void {
  if (!onAndroid()) return;
  let near: Near | null = null;
  const pass = (type: string, e: PointerEvent, n: Near): void => {
    n.seam.dispatchEvent(new PointerEvent(type, {
      bubbles: true, cancelable: true, composed: true, pointerId: e.pointerId, pointerType: e.pointerType, isPrimary: e.isPrimary,
      button: type === 'pointermove' ? -1 : 0, buttons: type === 'pointerup' ? 0 : 1, clientX: e.clientX + n.dx, clientY: e.clientY + n.dy,
    }));
  };
  window.addEventListener('pointerdown', (e) => {
    if (!e.isTrusted) return;
    if (near?.held) { e.stopImmediatePropagation(); return; }
    near = null;
    if (e.pointerType !== 'touch' || !e.isPrimary || !(e.target instanceof Element) || e.target.closest(OWN_DRAG)) return;
    const found = nearest(e.clientX, e.clientY);
    if (found) near = { ...found, id: e.pointerId, held: false };
  }, true);
  window.addEventListener('touchmove', (e) => {
    const n = near, at = e.touches[0];
    if (!n || !at) return;
    if (n.held) { if (e.cancelable) e.preventDefault(); return; }
    const x = Math.abs(at.clientX - n.x), y = Math.abs(at.clientY - n.y);
    if (!e.cancelable || e.touches.length > 1 || (n.upright ? x <= y : y <= x)) { near = null; return; }
    e.preventDefault();
    n.held = true;
    n.seam.dispatchEvent(new PointerEvent('pointerdown', {
      bubbles: true, cancelable: true, composed: true, pointerId: n.id, pointerType: 'touch', isPrimary: true, button: 0, buttons: 1, clientX: n.x + n.dx, clientY: n.y + n.dy,
    }));
  }, { capture: true, passive: false });
  window.addEventListener('pointermove', (e) => {
    if (!e.isTrusted || !near?.held || e.pointerId !== near.id) return;
    e.stopImmediatePropagation();
    pass('pointermove', e, near);
  }, true);
  for (const type of ['pointerup', 'pointercancel'] as const) {
    window.addEventListener(type, (e) => {
      if (!e.isTrusted || !near || e.pointerId !== near.id) return;
      const n = near;
      near = null;
      if (!n.held) return;
      e.stopImmediatePropagation();
      pass(type, e, n);
    }, true);
  }
}
