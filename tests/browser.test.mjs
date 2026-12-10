import assert from 'node:assert/strict';
import test from 'node:test';
import { draft, getCoverage, stagePreview, verifyPublication } from '../docs/model.mjs';

test('preparation needs both approved sources', () => {
  assert.deepEqual(getCoverage(new Set(['light-sheet'])), ['layout']);
  assert.deepEqual(getCoverage(new Set(['light-sheet', 'studio-plan'])), []);
});

test('publication needs approval and an exact match', () => {
  assert.deepEqual(verifyPublication(null, stagePreview(draft, 'matches')), { status: 'awaiting-approval' });
  assert.deepEqual(verifyPublication(draft, stagePreview(draft, 'missing-cover')), {
    status: 'blocked',
    differences: ['cover'],
  });
  assert.deepEqual(verifyPublication(draft, stagePreview(draft, 'changed-text')), {
    status: 'blocked',
    differences: ['body'],
  });
  assert.deepEqual(verifyPublication(draft, {
    revision: 'demo-05',
    content: { ...draft, title: 'Другой заголовок' },
  }), {
    status: 'blocked',
    differences: ['title'],
  });
  assert.deepEqual(verifyPublication(draft, stagePreview(draft, 'matches')), {
    status: 'published',
    revision: 'demo-04',
  });
});
