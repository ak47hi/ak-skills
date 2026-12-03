#!/usr/bin/env node
// Open a built explainer in a real browser and check what is drawn, at 1440, 1280 and 390 px wide, dark and
// light, stepping through every step of every diagram. Saves screenshots so you can look at each step yourself.
//
// Usage:
//   node check_render.mjs PAGE.html [--shots DIR] [--widths 1440,1280,390]
//
// Needs Playwright with Chromium. It is looked for in this order: the current folder, ~/.cache/viz-explain,
// the global npm folder. To set it up once (about 150 MB):
//   npm install --prefix ~/.cache/viz-explain playwright && npx --prefix ~/.cache/viz-explain playwright install chromium
// Exit 0 when clean, 1 on problems, 2 when Playwright is missing (the page itself is still fine to open).
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const args = process.argv.slice(2);
if (!args.length || args[0] === '-h' || args[0] === '--help') {
  console.log('usage: node check_render.mjs PAGE.html [--shots DIR] [--widths 1440,1280,390]');
  process.exit(args.length ? 0 : 2);
}
const page = resolve(args[0]);
const opt = k => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : null; };
const shots = opt('--shots');
const widths = (opt('--widths') || '1440,1280,390').split(',').map(Number);
if (!existsSync(page)) { console.error('error: no such file ' + page); process.exit(2); }

function loadPlaywright() {
  const places = [process.cwd(), join(homedir(), '.cache', 'viz-explain')];
  try { places.push(execSync('npm root -g', { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim().replace(/node_modules$/, '')); } catch {}
  for (const p of places) {
    try { return createRequire(join(p, 'noop.js'))('playwright'); } catch {}
  }
  return null;
}
const pw = loadPlaywright();
if (!pw) {
  console.error('Playwright is not installed, so the browser check was skipped. Set it up once with:\n  npm install --prefix ~/.cache/viz-explain playwright && npx --prefix ~/.cache/viz-explain playwright install chromium');
  process.exit(2);
}
if (shots) {
  mkdirSync(shots, { recursive: true });
  // Start clean, so a contact sheet never mixes in steps from an earlier run.
  for (const f of readdirSync(shots)) if (/^(sheet-|dark-|light-).*\.png$/.test(f)) rmSync(join(shots, f));
}

const problems = [];
const browser = await pw.chromium.launch();
for (const theme of ['dark', 'light']) {
  for (const width of widths) {
    // One pass runs with motion on, so the animations themselves are exercised; the rest use reduced motion and still frames.
    const live = theme === 'dark' && width === widths[0];
    const ctx = await browser.newContext({ viewport: { width, height: 900 }, colorScheme: theme, reducedMotion: live ? 'no-preference' : 'reduce' });
    const p = await ctx.newPage();
    const errors = [];
    p.on('console', m => { if (m.type() === 'error' && !/fonts\.(googleapis|gstatic)/.test(m.text())) errors.push(m.text()); });
    p.on('pageerror', e => errors.push(String(e)));
    await p.goto(pathToFileURL(page).href, { waitUntil: 'load' });
    await p.waitForFunction(() => window.__vizExplain, null, { timeout: 5000 }).catch(() => {});
    await p.waitForTimeout(150);
    const where = `${theme} ${width}px`;
    errors.forEach(e => problems.push(`${where}: console error: ${e}`));
    const stageCount = await p.evaluate(() => (window.__vizExplain ? window.__vizExplain.stages.length : -1));
    if (stageCount < 0) { problems.push(`${where}: the page did not start (no window.__vizExplain)`); await ctx.close(); continue; }
    // Page-wide checks.
    const page1 = await p.evaluate(() => {
      const out = [];
      if (document.documentElement.scrollWidth > innerWidth + 1) out.push(`the page scrolls sideways (${document.documentElement.scrollWidth}px wide)`);
      const small = [...document.querySelectorAll('p, li, dd, dt, summary, h1, h2, h3, a, button, span')].filter(e => e.offsetParent && e.textContent.trim() && !e.closest('svg') && parseFloat(getComputedStyle(e).fontSize) < 12);
      if (small.length) out.push(`${small.length} pieces of text under 12 px, such as "${small[0].textContent.trim().slice(0, 40)}"`);
      return out;
    });
    page1.forEach(x => problems.push(`${where}: ${x}`));
    // Contrast of body text on its background, both themes.
    const contrast = await p.evaluate(() => {
      const lum = c => { const m = c.match(/\d+(\.\d+)?/g).map(Number); const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
      const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
      const bgOf = e => { while (e) { const b = getComputedStyle(e).backgroundColor; if (b && !/rgba\(0, 0, 0, 0\)|transparent/.test(b)) return b; e = e.parentElement; } return 'rgb(255,255,255)'; };
      const bad = [];
      document.querySelectorAll('p, li, dd, dt, summary, .ln, .count').forEach(e => { if (!e.offsetParent || !e.textContent.trim()) return; const r = ratio(getComputedStyle(e).color, bgOf(e)); if (r < 4.5) bad.push(`${r.toFixed(2)}:1 "${e.textContent.trim().slice(0, 30)}"`); });
      return bad.slice(0, 3);
    });
    contrast.forEach(x => problems.push(`${where}: low contrast ${x}`));
    // Step through every stage.
    for (let s = 0; s < stageCount; s++) {
      const n = await p.evaluate(i => window.__vizExplain.stages[i].count, s);
      for (let k = 0; k < n; k++) {
        await p.evaluate(([i, j, a]) => window.__vizExplain.stages[i].go(j, a), [s, k, live && k > 0]);
        if (live && k > 0) await p.waitForTimeout(1000);
        const geo = await p.evaluate(i => {
          const st = window.__vizExplain.stages[i].el; const out = [];
          const svg = st.querySelector('.diagram svg');
          if (svg) {
            const boxes = [...svg.querySelectorAll('g.n:not(.hidden)')].map(g => { const r = g.querySelector('rect.box'); return r ? { id: g.dataset.id, b: r.getBBox(), g } : null; }).filter(Boolean);
            svg.querySelectorAll('g.n:not(.hidden) .cell').forEach(c => { const r = c.querySelector('rect').getBBox(), t = c.querySelector('text').getBBox(); if (t.width > r.width + 0.5) out.push(`table cell "${c.querySelector('text').textContent}" is wider than its cell`); });
            boxes.forEach(({ id, b, g }) => {
              g.querySelectorAll(':scope > text').forEach(t => { if (!t.textContent) return; const tb = t.getBBox(); if (tb.x < b.x - 0.5 || tb.x + tb.width > b.x + b.width + 0.5) out.push(`label "${t.textContent}" spills out of box ${id}`); });
            });
            for (let a = 0; a < boxes.length; a++) for (let c = a + 1; c < boxes.length; c++) { const A = boxes[a].b, B = boxes[c].b; if (A.x < B.x + B.width && B.x < A.x + A.width && A.y < B.y + B.height && B.y < A.y + A.height) out.push(`boxes ${boxes[a].id} and ${boxes[c].id} overlap`); }
            const plain = boxes.filter(x => !x.g.querySelector('.cell'));
            const sizes = new Set(plain.map(x => Math.round(x.b.width) + 'x' + Math.round(x.b.height)));
            if (sizes.size > 1) out.push(`peer boxes differ in size: ${[...sizes].join(', ')}`);
            const toks = [...svg.querySelectorAll('.tok')].map(t => t.getBoundingClientRect());
            for (let a = 0; a < toks.length; a++) for (let c = a + 1; c < toks.length; c++) { const A = toks[a], B = toks[c]; if (A.left < B.right - 2 && B.left < A.right - 2 && A.top < B.bottom - 2 && B.top < A.bottom - 2) out.push('two moving records sit on top of each other'); }
            const vb = svg.viewBox.baseVal;
            svg.querySelectorAll('.tok').forEach(t => { const r = t.getBBox(); const m = t.transform.baseVal.consolidate(); const x = m ? m.matrix.e : 0, y = m ? m.matrix.f : 0; if (x + r.x < 0 || y + r.y < 0 || x + r.x + r.width > vb.width || y + r.y + r.height > vb.height) out.push(`a moving record "${t.textContent}" is outside the diagram`); });
            const labelPx = svg.getBoundingClientRect().width / vb.width * 12;
            if (labelPx < 9.5 && innerWidth > 600) out.push(`diagram is scaled down so far that labels are ${labelPx.toFixed(1)} px`);
          }
          const frame = st.querySelector('.diagram');
          if (frame && innerWidth >= 1280 && frame.scrollWidth > frame.clientWidth + 2) out.push(`the diagram is ${frame.scrollWidth - frame.clientWidth} px wider than its frame, so part of it is hidden; use fewer columns or shorter labels`);
          if (frame) {
            const fr = frame.getBoundingClientRect(); const lit = [...st.querySelectorAll('g.n.on:not(.hidden) rect.box')].map(r => ({ id: r.parentNode.dataset.id, b: r.getBoundingClientRect() }));
            const inside = x => x.b.right <= fr.right + 2 && x.b.left >= fr.left - 2;
            if (lit.length) {
              const span = Math.max(...lit.map(x => x.b.right)) - Math.min(...lit.map(x => x.b.left));
              const missing = lit.filter(x => !inside(x));
              // All lit boxes must show when they fit side by side in the frame; on a phone, at least one must.
              if (span <= frame.clientWidth - 16 ? missing.length : missing.length === lit.length) out.push(`a box this step is about is outside the visible diagram (${missing.map(x => x.id).join(', ')})`);
            }
          }
          const text = st.querySelector('.steptext');
          if (!text || !text.textContent.trim()) out.push('the step has no text');
          const pre = st.querySelector('.codewrap pre');
          if (pre && pre.querySelector('.ln.hl')) { const hl = pre.querySelector('.ln.hl'); const top = hl.offsetTop - pre.scrollTop; if (top < -2 || top > pre.clientHeight) out.push('the highlighted code line is scrolled out of view'); }
          return out;
        }, s);
        geo.forEach(x => problems.push(`${where}: diagram ${s + 1} step ${k + 1}: ${x}`));
        if (shots && (width === widths[0] || width < 600)) {
          await p.evaluate(i => window.__vizExplain.stages[i].el.scrollIntoView(), s);
          await p.locator('.stage').nth(s).screenshot({ path: join(shots, `${theme}-${width}-diagram${s + 1}-step${k + 1}.png`) });
        }
      }
    }
    // A term box opens on hover, has text, stays inside the window, and Esc closes it.
    const term = p.locator('button.term').first();
    if (await term.count()) {
      await term.scrollIntoViewIfNeeded();
      await term.hover();
      await p.waitForTimeout(50);
      const tb = await p.evaluate(() => { const b = document.getElementById('termbox'); const r = b.getBoundingClientRect(); return { shown: getComputedStyle(b).display !== 'none', text: b.textContent.trim().length, inside: r.left >= 0 && r.right <= innerWidth + 1 }; });
      if (!tb.shown || !tb.text) problems.push(`${where}: hovering a term opens no box with text`);
      else if (!tb.inside) problems.push(`${where}: the term box runs off the window`);
      await p.keyboard.press('Escape');
      const closed = await p.evaluate(() => getComputedStyle(document.getElementById('termbox')).display === 'none');
      if (!closed) problems.push(`${where}: Esc does not close the term box`);
    }
    // Keyboard: focus the first stage and press the right arrow.
    if (stageCount) {
      await p.evaluate(() => window.__vizExplain.stages[0].go(0, false));
      await p.locator('.stage').first().focus();
      const before = await p.locator('.stage').first().locator('.count').textContent();
      await p.keyboard.press('ArrowRight');
      const after = await p.locator('.stage').first().locator('.count').textContent();
      const total = await p.evaluate(() => window.__vizExplain.stages[0].count);
      if (total > 1 && before === after) problems.push(`${where}: the right arrow key does not move to the next step`);
    }
    if (shots && (width === widths[0] || width < 600)) await p.screenshot({ path: join(shots, `${theme}-${width}-page.png`), fullPage: true });
    await ctx.close();
  }
}
// Contact sheets: every step of a diagram, four to an image, so the whole sequence is reviewed at a glance.
if (shots) {
  const files = readdirSync(shots).filter(f => f.startsWith(`light-${widths[0]}-diagram`) && f.endsWith('.png'));
  const byDiagram = {};
  files.forEach(f => { const m = f.match(/diagram(\d+)-step(\d+)\.png$/); if (m) (byDiagram[m[1]] = byDiagram[m[1]] || []).push([+m[2], f]); });
  const sp = await (await browser.newContext({ viewport: { width: 1800, height: 1000 }, deviceScaleFactor: 1 })).newPage();
  for (const [d, all] of Object.entries(byDiagram)) {
    all.sort((a, b) => a[0] - b[0]);
    // Four steps to a sheet, two by two, so the words stay readable when the image is viewed whole.
    for (let part = 0; part * 4 < all.length; part++) {
    const list = all.slice(part * 4, part * 4 + 4);
    const imgs = list.map(([k, f]) => `<figure><figcaption>Step ${k}</figcaption><img src="data:image/png;base64,${readFileSync(join(shots, f)).toString('base64')}"></figure>`).join('');
    await sp.setContent(`<style>body{margin:0;background:#fff;font:600 20px system-ui}main{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;padding:12px}figure{margin:0}img{width:100%;border:1px solid #ccc}figcaption{margin:0 0 4px}</style><main>${imgs}</main>`);
    await sp.screenshot({ path: join(shots, `sheet-diagram${d}${all.length > 4 ? '-' + (part + 1) : ''}.png`), fullPage: true });
    }
  }
}
await browser.close();
const uniq = [...new Set(problems)];
uniq.forEach(x => console.log('problem:', x));
console.log(`${uniq.length} problems` + (shots ? `; screenshots in ${resolve(shots)}` : ''));
process.exit(uniq.length ? 1 : 0);
