import { comparePreview, draft, getCoverage, stagePreview, verifyPublication } from './model.mjs';

const sourceLight = document.querySelector('#source-light');
const sourceLayout = document.querySelector('#source-layout');
const coverage = document.querySelector('#coverage');
const prepare = document.querySelector('#prepare');
const approve = document.querySelector('#approve');
const scenario = document.querySelector('#scenario');
const publish = document.querySelector('#publish');
const feedback = document.querySelector('#feedback');
const previewCover = document.querySelector('#preview-cover');
const coverPending = document.querySelector('#cover-pending');
const previewRevision = document.querySelector('#preview-revision');
const draftEmpty = document.querySelector('#draft-empty');
const draftArticle = document.querySelector('#draft');
const draftStatus = document.querySelector('#draft-status');
const fieldLabels = { title: 'заголовок', body: 'текст', cover: 'обложка' };
const aspectLabels = { light: 'освещение', layout: 'размещение' };

let prepared = false;
let approved = null;
let preview = null;
let result = null;

function missingAspects() {
  const vetted = new Set();
  if (sourceLight.checked) vetted.add('light-sheet');
  if (sourceLayout.checked) vetted.add('studio-plan');
  return getCoverage(vetted);
}

function render() {
  const missing = missingAspects();
  sourceLight.disabled = prepared;
  sourceLayout.disabled = prepared;
  prepare.disabled = prepared;
  coverage.textContent = missing.length
    ? `Ожидает проверки: ${missing.map(aspect => aspectLabels[aspect]).join(', ')}.`
    : 'Покрытие: 2 из 2 обязательных тем.';
  delete coverage.dataset.state;

  const published = result?.status === 'published';
  approve.disabled = !prepared || Boolean(approved);
  draftEmpty.hidden = prepared;
  draftArticle.hidden = !prepared;
  draftStatus.textContent = approved
    ? 'Одобренная версия сохранена'
    : prepared ? 'Ожидает согласования' : 'Ожидает проверки источников';

  scenario.disabled = !prepared || published;
  publish.disabled = !approved || published;
  previewRevision.textContent = preview ? `Ревизия ${preview.revision}` : 'Ожидает подготовки черновика';
  document.querySelector('#preview-title').textContent = preview?.content.title ?? 'Заголовок статьи';
  document.querySelector('#preview-text').textContent = preview?.content.body ?? 'Подготовьте черновик, чтобы увидеть материал.';
  previewCover.hidden = !preview?.content.cover;
  coverPending.hidden = !previewCover.hidden;
  coverPending.textContent = preview ? 'Обложка ещё загружается' : 'Здесь появится обложка';

  const differences = approved ? comparePreview(approved, preview) : [];
  for (const field of Object.keys(fieldLabels)) {
    const indicator = document.querySelector(`#check-${field}`);
    const differs = differences.includes(field);
    indicator.dataset.state = approved ? differs ? 'mismatch' : 'match' : 'waiting';
    indicator.textContent = approved ? differs ? 'Расхождение' : 'Совпадает' : 'Ожидает согласования';
  }
}

function showFeedback(text, state = 'waiting') {
  feedback.textContent = text;
  feedback.dataset.state = state;
}

for (const checkbox of [sourceLight, sourceLayout]) {
  checkbox.addEventListener('change', () => {
    render();
    showFeedback(missingAspects().length
      ? 'Отметьте оба источника как проверенные и подготовьте черновик.'
      : 'Обе темы покрыты. Можно подготовить черновик.');
  });
}

prepare.addEventListener('click', () => {
  if (missingAspects().length) {
    coverage.dataset.state = 'mismatch';
    coverage.textContent = 'Подготовка остановлена. Проверьте источник для каждой обязательной темы.';
    showFeedback('Подготовка остановлена. Проверьте источник для каждой обязательной темы.', 'mismatch');
    return;
  }

  prepared = true;
  preview = stagePreview(draft, scenario.value);
  document.querySelector('#draft-headline').textContent = draft.title;
  document.querySelector('#draft-text').textContent = draft.body;
  render();
  showFeedback('Черновик готов. Прочитайте и согласуйте его.');
});

approve.addEventListener('click', () => {
  approved = Object.freeze({ ...draft });
  render();
  showFeedback('Одобренная версия сохранена. Запустите имитацию публикации, чтобы проверить текущую ревизию.');
});

scenario.addEventListener('change', () => {
  preview = stagePreview(draft, scenario.value);
  result = null;
  render();
  showFeedback(approved ? 'Выбрана новая ревизия. Перед публикацией она пройдёт сверку.' : 'Согласуйте черновик.');
});

publish.addEventListener('click', () => {
  if (result?.status === 'published') return;

  result = verifyPublication(approved, preview);
  render();
  if (result.status === 'blocked') {
    const fields = result.differences.map(field => fieldLabels[field]).join(', ');
    showFeedback(`Публикация заблокирована. Расхождение в проверяемых полях: ${fields}.`, 'mismatch');
  } else if (result.status === 'published') {
    showFeedback(`Ревизия ${result.revision} опубликована в симуляторе.`, 'match');
  }
});

document.querySelector('#reset').addEventListener('click', () => {
  prepared = false;
  approved = null;
  preview = null;
  result = null;
  sourceLight.checked = true;
  sourceLayout.checked = false;
  scenario.value = 'missing-cover';
  render();
  showFeedback('Отметьте оба источника как проверенные и подготовьте черновик.');
  sourceLight.focus();
});

render();
