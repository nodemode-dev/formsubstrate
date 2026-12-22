import { q, setClass, setStyleVar } from './dom';
import { t } from './i18n';
import { icon } from './icons';

const NAV_MIN = 180, NAV_MAX = 420, NAV_DEFAULT = 232, NAV_COLLAPSE = 120;
const WIDTH_KEY = 'formsubstrate.homeNav';
const HIDDEN_KEY = 'formsubstrate.homeNavHidden';

export const sideSeam = (): string => `<div class="cv-home-resizer" role="separator" aria-orientation="vertical" tabindex="0" aria-valuemin="${NAV_MIN}" aria-valuemax="${NAV_MAX}" aria-valuenow="${NAV_DEFAULT}" title="${t('Drag to resize, double-click to reset')}" aria-label="${t('Resize side panel')}"></div>
    <button class="cv-home-nav-hide" type="button" title="${t('Hide the side panel')}" aria-label="${t('Hide the side panel')}">${icon('chevronLeft', 14)}</button>
    <button class="cv-home-nav-show" type="button" title="${t('Show the side panel')}" aria-label="${t('Show the side panel')}">${icon('chevronRight', 14)}</button>`;

export function mountSidePanel(root: HTMLElement): void {
  const seam = q<HTMLElement>(root, '.cv-home-resizer');
  const side = q<HTMLElement>(root, '.cv-home-nav');
  const hideTab = q<HTMLElement>(root, '.cv-home-nav-hide');
  const showTab = q<HTMLElement>(root, '.cv-home-nav-show');
  let width = NAV_DEFAULT;
  const paint = (w: number): void => {
    width = Math.round(Math.max(NAV_MIN, Math.min(NAV_MAX, w)));
    setStyleVar(root, '--cv-home-nav-w', `${width}px`);
    if (seam.getAttribute('aria-valuenow') !== String(width)) seam.setAttribute('aria-valuenow', String(width));
  };
  const save = (): void => {
    try {
      localStorage.setItem(WIDTH_KEY, `${width}px`);
      localStorage.setItem(HIDDEN_KEY, root.classList.contains('is-nav-hidden') ? '1' : '0');
    } catch (e) {
      console.error('[side panel] save failed:', e);
    }
  };
  const hide = (on: boolean): void => { setClass(root, 'is-nav-hidden', on); save(); };
  try {
    const kept = parseFloat(localStorage.getItem(WIDTH_KEY) ?? '');
    if (Number.isFinite(kept)) paint(kept);
    setClass(root, 'is-nav-hidden', localStorage.getItem(HIDDEN_KEY) === '1');
  } catch (e) {
    console.error('[side panel] read failed:', e);
  }
  hideTab.addEventListener('click', () => { hide(true); showTab.focus({ preventScroll: true }); });
  showTab.addEventListener('click', () => { hide(false); hideTab.focus({ preventScroll: true }); });
  seam.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    e.preventDefault();
    seam.setPointerCapture(e.pointerId);
    const x0 = e.clientX;
    const start = side.getBoundingClientRect().width || width;
    setClass(seam, 'is-dragging', true);
    const move = (ev: PointerEvent): void => {
      const raw = start + ev.clientX - x0;
      if (raw < NAV_COLLAPSE) { paint(start); end(); hide(true); return; }
      paint(raw);
    };
    const end = (): void => {
      setClass(seam, 'is-dragging', false);
      seam.removeEventListener('pointermove', move);
      seam.removeEventListener('pointerup', end);
      seam.removeEventListener('pointercancel', end);
      save();
    };
    seam.addEventListener('pointermove', move);
    seam.addEventListener('pointerup', end);
    seam.addEventListener('pointercancel', end);
  });
  seam.addEventListener('dblclick', () => { paint(NAV_DEFAULT); save(); });
  seam.addEventListener('keydown', (e) => {
    const step = e.shiftKey ? 32 : 8;
    const to = e.key === 'ArrowRight' ? width + step : e.key === 'ArrowLeft' ? width - step : e.key === 'Home' ? NAV_MIN : e.key === 'End' ? NAV_MAX : e.key === 'Enter' ? NAV_DEFAULT : NaN;
    if (Number.isNaN(to)) return;
    e.preventDefault();
    paint(to);
    save();
  });
}
