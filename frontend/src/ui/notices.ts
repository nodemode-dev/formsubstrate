import { el, q, setHidden, setText } from './dom';
import { onLanguage, t } from './i18n';

async function noticesText(): Promise<string> {
  const res = await fetch('/api/notices', { headers: { Accept: 'text/plain' } });
  if (!res.ok) throw new Error(res.statusText);
  return res.text();
}

// The full licence texts of what ships in Substrate, read from the engine when Open is pressed (the file is large, so
// it is fetched once and never on opening Preferences).
export function noticesBlock(): HTMLElement {
  const block = el('<div class="cv-prefs-notices"><div class="cv-prefs-actions"><button class="cv-btn" type="button"></button></div><pre class="cv-prefs-notices-text" tabindex="0" hidden></pre></div>');
  const button = q<HTMLButtonElement>(block, 'button');
  const text = q(block, 'pre');
  const label = (): void => setText(button, t('Open'));
  label();
  onLanguage(label);
  let state: 'idle' | 'loading' | 'shown' = 'idle';
  button.addEventListener('click', () => {
    if (state !== 'idle') return;
    state = 'loading';
    setText(text, t('Loading'));
    setHidden(text, false);
    noticesText()
      .then((body) => { setText(text, body); state = 'shown'; setHidden(button, true); })
      .catch(() => { setText(text, t('Engine offline')); state = 'idle'; });
  });
  return block;
}
