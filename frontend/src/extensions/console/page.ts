import { openDockPane } from '../../ui/dock-panes';

export const CONSOLE_PAGE = 'formsubstrate:console-page';
let wanted = '';

export function takeWantedPage(): string {
  const page = wanted;
  wanted = '';
  return page;
}

export function openConsolePage(page: string): void {
  wanted = page;
  openDockPane('console');
  window.dispatchEvent(new CustomEvent(CONSOLE_PAGE, { detail: page }));
}
