import { t } from './i18n';
import { toast } from './toast';

export interface DesktopEntryStatus { outcome: string; appimage: boolean; enabled: boolean; path: string }

const call = async <T>(cmd: string, args?: Record<string, unknown>): Promise<T | null> => {
  if (!('__TAURI_INTERNALS__' in window)) return null;
  try {
    const core = await import('@tauri-apps/api/core');
    return await core.invoke<T>(cmd, args);
  } catch {
    return null;
  }
};

export const desktopEntryStatus = (): Promise<DesktopEntryStatus | null> => call<DesktopEntryStatus>('desktop_entry_status');

export const setDesktopEntry = (on: boolean): Promise<unknown> => call('desktop_entry_set', { on });

export async function announceDesktopEntry(): Promise<void> {
  const status = await desktopEntryStatus();
  if (status?.outcome !== 'added') return;
  toast(t('Substrate was added to your applications menu. You can remove it now or turn this off at any time in Preferences.'), 'info', {
    actions: [{ label: t('Remove'), run: () => { void setDesktopEntry(false); } }],
  });
}
