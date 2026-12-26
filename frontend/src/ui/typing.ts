import { onAndroid } from '../io/android';

const FIELD = 'input:not([type="checkbox"], [type="radio"], [type="range"], [type="button"], [type="color"], [type="file"]), textarea, select, [contenteditable="true"]';
const FINGER_SLOP = 10;
export const FINGER_REACH = 22;

export const isField = (node: EventTarget | null): node is HTMLElement => node instanceof HTMLElement && node.matches(FIELD);

export const isFinger = (e: PointerEvent | MouseEvent): boolean => (e as PointerEvent).pointerType === 'touch';

export const reach = (e: PointerEvent, mouse: number): number => (isFinger(e) ? FINGER_REACH : mouse);

export const slop = (e: PointerEvent, mouse: number): number => (isFinger(e) ? FINGER_SLOP : mouse);

export function typingIn(within: Node): HTMLElement | null {
  const at = document.activeElement;
  return isField(at) && within.contains(at) ? at : null;
}

function revealCaret(scroller: HTMLElement): void {
  const node = document.getSelection()?.focusNode ?? null;
  const line = (node instanceof Element ? node : node?.parentElement)?.closest('.cm-line');
  if (!line || !scroller.contains(line)) return;
  const at = line.getBoundingClientRect(), box = scroller.getBoundingClientRect();
  if (at.bottom > box.bottom) scroller.scrollTop += Math.min(at.bottom - box.bottom, at.top - box.top);
  else if (at.top < box.top) scroller.scrollTop -= box.top - at.top;
}

export function revealField(within: Node): void {
  const field = typingIn(within);
  const scroller = field?.closest<HTMLElement>('.cm-scroller');
  if (scroller) revealCaret(scroller);
  else field?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
}

export function followKeyboard(): void {
  let frame = 0;
  window.addEventListener('resize', () => {
    if (!onAndroid() || frame) return;
    frame = requestAnimationFrame(() => {
      frame = requestAnimationFrame(() => { frame = 0; revealField(document); });
      revealField(document);
    });
  });
}

export function closeUnlessKeyboard(close: () => void, place: () => void): void {
  let wide = window.innerWidth;
  window.addEventListener('resize', () => {
    const same = window.innerWidth === wide;
    wide = window.innerWidth;
    if (same && onAndroid()) place(); else close();
  });
}
