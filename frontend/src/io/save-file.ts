import { bridge, call } from './android';
import { owner } from './window-token';

export interface SavedFolder { files: number; of: number; name: string }

export const systemPlaces = (): boolean => bridge() !== null;

export const placeOf = (path: string): string => (systemPlaces() ? path.replace(/^.*?\/(?=Projects(?:\/|$))/, '') : path);

function anchorDownload(blob: Blob, name: string): void {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}

async function toOutbox(blob: Blob, name: string): Promise<string> {
  const headers = { 'Content-Type': 'application/octet-stream' };
  return (await owner<{ path: string }>(`/api/android/outbox?name=${encodeURIComponent(name)}`, { method: 'POST', headers, body: blob })).path;
}

export async function saveFile(path: string, name: string, mime = 'application/octet-stream'): Promise<string> {
  const b = bridge();
  return b ? call((token) => b.save(token, path, name, mime)) : '';
}

export async function saveBlob(blob: Blob, name: string): Promise<string> {
  if (!bridge()) { anchorDownload(blob, name); return name; }
  return saveFile(await toOutbox(blob, name), name, blob.type || undefined);
}

export async function saveFolder(path: string): Promise<SavedFolder | null> {
  const b = bridge();
  if (!b) return null;
  const said = await call((token) => b.saveFolder(token, path));
  return said ? JSON.parse(said) as SavedFolder : null;
}
