import { saveBlob, saveFile, saveFolder, systemPlaces } from '../io/save-file';
import type { Commands } from './commands';
import { confirmAction } from './dialogs';
import { t } from './i18n';
import { toast } from './toast';
import type { WorkspaceStore } from './workspace-store';

export const SAVE_COPY = 'formsubstrate:save-copy';

export interface SaveCopy { path: string; kind: 'file' | 'dir' }

interface Deps { store: WorkspaceStore; commands: Commands; unsaved: (path: string) => string | null }

export const askSaveCopy = (detail: SaveCopy): void => { window.dispatchEvent(new CustomEvent<SaveCopy>(SAVE_COPY, { detail })); };

async function copyFile(d: Deps, root: string, path: string): Promise<void> {
  const name = path.slice(path.lastIndexOf('/') + 1);
  const text = d.unsaved(path);
  const saved = text === null ? await saveFile(`${root}/${path}`, name) : await saveBlob(new Blob([text]), name);
  if (saved) toast(`${t('Saved')}: ${saved}`);
}

async function copyFolder(d: Deps, root: string, path: string): Promise<void> {
  const dirty = d.store.docs.some((x) => x.modified && (!path || x.path.startsWith(`${path}/`)));
  if (dirty && !(await confirmAction('Save a Copy', t('Some files have unsaved changes.'), 'Save a Copy'))) return;
  const got = await saveFolder(path ? `${root}/${path}` : root);
  if (!got) return;
  const short = got.files < got.of;
  toast(`${t('Saved')}: ${got.name} · ${got.files}${short ? ` / ${got.of}` : ''} ${t('files')}`, short ? 'error' : 'info');
}

export function installSaveCopy(d: Deps): void {
  if (!systemPlaces()) return;
  d.commands.add({
    id: 'save-copy', label: 'Save a Copy...', enabled: () => !!d.store.workspace && !!d.store.active && d.store.active.id === d.store.active.path,
    run: () => { if (d.store.active) askSaveCopy({ path: d.store.active.path, kind: 'file' }); },
  });
  window.addEventListener(SAVE_COPY, (e) => {
    const { path, kind } = (e as CustomEvent<SaveCopy>).detail;
    const root = d.store.workspace?.path;
    if (!root) return;
    void (kind === 'dir' ? copyFolder(d, root, path) : copyFile(d, root, path)).catch((err: unknown) => toast(err instanceof Error ? err.message : String(err), 'error'));
  });
}
