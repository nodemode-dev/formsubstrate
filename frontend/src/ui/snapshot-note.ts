import { t } from './i18n';

export const leftOut = (skipped?: string[]): string => (skipped?.length ? ` ${t('Git repositories without a commit are not in the snapshot')}: ${skipped.join(', ')}.` : '');
