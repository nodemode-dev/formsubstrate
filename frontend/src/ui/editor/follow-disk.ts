import { listDir, readFile, statusOf } from '../../io/workspace';
import { t } from '../i18n';
import { toast } from '../toast';
import { baseName } from './languages';

export interface CleanFile { path: string; mtime: number }

export interface DiskFollowerDeps {
  clean(): CleanFile[];
  reload(path: string): Promise<boolean>;
}

const NAMED = 3;

const folderOf = (path: string): string => path.slice(0, Math.max(0, path.lastIndexOf('/')));

async function timesIn(folder: string): Promise<Map<string, number>> {
  try {
    return new Map((await listDir(folder)).entries.map((e) => [e.path, e.mtime]));
  } catch (err) {
    if (statusOf(err) === 404) return new Map();
    throw err;
  }
}

async function timeOf(path: string): Promise<number | null | undefined> {
  try {
    return (await readFile(path)).mtime;
  } catch (err) {
    return statusOf(err) === 404 ? null : undefined;
  }
}

export function followDisk(deps: DiskFollowerDeps): () => void {
  const gone = new Set<string>();
  let running = false;
  let again = false;

  const check = async (file: CleanFile, listed: number | undefined, lost: string[]): Promise<void> => {
    const now = listed ?? await timeOf(file.path);
    if (now === undefined) return;
    if (now === null) {
      if (!gone.has(file.path)) lost.push(baseName(file.path));
      gone.add(file.path);
      return;
    }
    gone.delete(file.path);
    if (now !== file.mtime) await deps.reload(file.path);
  };

  const pass = async (): Promise<void> => {
    const files = deps.clean();
    const lost: string[] = [];
    const folders = new Map<string, CleanFile[]>();
    for (const f of files) folders.set(folderOf(f.path), [...(folders.get(folderOf(f.path)) ?? []), f]);
    await Promise.all([...folders].map(async ([folder, inside]) => {
      try {
        const times = await timesIn(folder);
        for (const f of inside) await check(f, times.get(f.path), lost);
      } catch (err) {
        console.warn('open files could not be compared with the disk', err);
      }
    }));
    for (const path of [...gone]) if (!files.some((f) => f.path === path)) gone.delete(path);
    if (lost.length) toast(`${lost.slice(0, NAMED).join(', ')}${lost.length > NAMED ? ` (+${lost.length - NAMED} ${t('more')})` : ''}: ${t('no longer on disk. The text stays in the tab.')}`, 'info');
  };

  return () => {
    if (running) { again = true; return; }
    running = true;
    void (async () => {
      do {
        again = false;
        await pass();
      } while (again);
    })().finally(() => { running = false; });
  };
}
