export const sources = Object.freeze([
  Object.freeze({ id: 'light-sheet', aspect: 'light' }),
  Object.freeze({ id: 'studio-plan', aspect: 'layout' }),
]);

export const draft = Object.freeze({
  title: 'Как собрать настольную студию для съёмки образцов',
  body: 'Поставьте осветительный модуль сбоку от образца. Разместите подставку в центре стола. Сделайте пробный кадр и проверьте, где падает тень.',
  cover: 'studio-cover-v1',
});

export function getCoverage(vettedSourceIds) {
  const covered = new Set(sources.filter(source => vettedSourceIds.has(source.id)).map(source => source.aspect));
  return ['light', 'layout'].filter(aspect => !covered.has(aspect));
}

export function stagePreview(article, scenario) {
  return Object.freeze({
    revision: {
      'missing-cover': 'demo-02',
      'changed-text': 'demo-03',
      matches: 'demo-04',
    }[scenario],
    content: Object.freeze({
      ...article,
      body: scenario === 'changed-text' ? `${article.body} Затем снимите образец при прямом свете.` : article.body,
      cover: scenario === 'missing-cover' ? null : article.cover,
    }),
  });
}

export function comparePreview(approved, preview) {
  return ['title', 'body', 'cover'].filter(field => approved[field] !== preview.content[field]);
}

export function verifyPublication(approved, preview) {
  if (!approved || !preview) return { status: 'awaiting-approval' };

  const differences = comparePreview(approved, preview);
  if (differences.length > 0) return { status: 'blocked', differences };

  return { status: 'published', revision: preview.revision };
}
