const test = require('node:test');
const assert = require('node:assert');

test('backend /health returns healthy', async () => {
  const res = await fetch('http://localhost:3000/health');
  assert.strictEqual(res.status, 200);
  const body = await res.json();
  assert.strictEqual(body.status, 'healthy');
  assert.strictEqual(body.db, 'connected');
});

test('backend /api/fixtures returns array', async () => {
  const res = await fetch('http://localhost:3000/api/fixtures');
  assert.strictEqual(res.status, 200);
  const body = await res.json();
  assert.ok(Array.isArray(body));
});