import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { chromium } from 'playwright';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), 'web');
let server, browser, base;

before(async () => {
  server = createServer(async (req, res) => {
    try {
      const name = new URL(req.url, 'http://localhost').pathname.slice(1) || 'index.html';
      if (!['index.html', 'main.js', 'assets.js', 'timeline.json', 'story.json'].includes(name)) {
        res.writeHead(404).end();
        return;
      }
      const content = await readFile(path.join(root, name));
      const type = name.endsWith('.js') ? 'text/javascript' : name.endsWith('.json') ? 'application/json' : 'text/html';
      res.writeHead(200, { 'Content-Type': type }).end(content);
    } catch (error) {
      res.writeHead(500).end(String(error));
    }
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  base = `http://127.0.0.1:${server.address().port}`;
  browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-gpu'] });
});

after(async () => {
  await browser?.close();
  await new Promise(resolve => server.close(resolve));
});

test('watermark persists across scenes and the story uses its timeline', async () => {
  const page = await browser.newPage();
  await page.goto(base);
  await page.waitForFunction(() => window.ready);
  const result = await page.evaluate(() => {
    const canvas = document.querySelector('canvas'), ctx = canvas.getContext('2d');
    return [60, 500, 980, 1280, 1620].map(frame => {
      window.renderFrame(frame);
      return [...ctx.getImageData(750, 340, 1, 1).data];
    });
  });
  for (const pixel of result) {
    assert.ok(pixel[0] < 65 && pixel[1] < 80 && pixel[2] < 95 && pixel[3] === 255);
  }
  await page.close();
});

test('both leader assets animate and show different expressions', async () => {
  const page = await browser.newPage();
  await page.goto(base);
  await page.waitForFunction(() => window.ready);
  const changes = await page.evaluate(async () => {
    const { leader } = await import('./assets.js');
    const canvas = document.createElement('canvas');
    canvas.width = 400; canvas.height = 400;
    const ctx = canvas.getContext('2d');
    function image(person, time, expression, gesture) {
      ctx.clearRect(0, 0, 400, 400);
      leader(ctx, 200, 30, person, 1, { time, expression, gesture });
      return ctx.getImageData(0, 0, 400, 400).data;
    }
    function difference(a, b) {
      let changed = 0;
      for (let i = 0; i < a.length; i += 4) {
        if (a[i] !== b[i] || a[i + 1] !== b[i + 1] || a[i + 2] !== b[i + 2] || a[i + 3] !== b[i + 3]) changed++;
      }
      return changed;
    }
    return ['trump', 'xi'].map(person => ({
      movement: difference(image(person, 0, 'neutral', 'gesture'), image(person, 1, 'neutral', 'gesture')),
      expression: difference(image(person, 1, 'happy', 'idle'), image(person, 1, 'concerned', 'idle'))
    }));
  });
  for (const change of changes) {
    assert.ok(change.movement > 300, `Too little movement: ${change.movement}`);
    assert.ok(change.expression > 100, `Expressions look identical: ${change.expression}`);
  }
  await page.close();
});

test('an unmatched narration segment fails visibly', async () => {
  const page = await browser.newPage();
  await page.route('**/story.json', async route => {
    const story = JSON.parse(await readFile(path.join(root, 'story.json'), 'utf8'));
    story.segments[0].id = 'unmatched';
    await route.fulfill({ json: story });
  });
  const errorPromise = page.waitForEvent('pageerror', { timeout: 5000 });
  await page.goto(base);
  assert.match((await errorPromise).message, /unmatched narration segment/);
  assert.equal(await page.evaluate(() => window.ready === true), false);
  await page.close();
});
