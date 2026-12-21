const {chromium} = require('../out/browser/node_modules/playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const base = process.argv[2] || 'http://127.0.0.1:8080';
const evidence = path.resolve(__dirname, '../doc/task1/evidence');

function unzip(bytes) {
  const files = {}; let cursor = 0;
  while (bytes.readUInt32LE(cursor) === 0x04034b50) {
    const size = bytes.readUInt32LE(cursor + 18), nameLength = bytes.readUInt16LE(cursor + 26), extra = bytes.readUInt16LE(cursor + 28);
    const name = bytes.subarray(cursor + 30, cursor + 30 + nameLength).toString('utf8');
    const start = cursor + 30 + nameLength + extra;
    files[name] = bytes.subarray(start, start + size).toString('utf8');
    cursor = start + size;
  }
  return files;
}

(async () => {
  fs.mkdirSync(evidence, {recursive: true});
  const browser = await chromium.launch({channel: 'chrome', headless: true});
  const page = await browser.newPage({viewport: {width: 1440, height: 1120}, deviceScaleFactor: 1});
  const errors = [], external = [], results = [], requests = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  page.on('request', request => {
    if (!request.url().startsWith(base) && !request.url().startsWith('blob:')) external.push(request.url());
    if (request.url() === base + '/api/compile') requests.push(request.postDataJSON());
  });
  let hold = false, release;
  await page.route('**/api/compile', async route => {
    if (hold) await new Promise(resolve => { release = resolve; });
    await route.continue();
  });
  async function step(selector = '#run') {
    const response = page.waitForResponse(response => response.url() === base + '/api/compile');
    await page.locator(selector).click();
    const payload = await (await response).json();
    await page.waitForFunction(() => !document.getElementById('run').disabled);
    assert.equal(payload.status, 'ok', payload.message);
    return payload;
  }
  async function runTo(target) {
    let result;
    do { result = await step(); } while (result.stage !== target);
    return result;
  }
  async function exportFiles(filename) {
    const promise = page.waitForEvent('download');
    await page.locator('#download').click();
    const download = await promise;
    const file = path.resolve(__dirname, '../out/browser', filename);
    await download.saveAs(file);
    return unzip(fs.readFileSync(file));
  }
  async function fitTree() {
    await page.locator('#tree-fit').click();
    assert.equal(await page.locator('#ast-svg').isVisible(), true);
    assert.ok((await page.locator('#ast-svg').boundingBox()).height <= (await page.locator('#ast-canvas').boundingBox()).height);
  }
  try {
    await page.goto(base);
    await page.waitForFunction(() => !document.getElementById('run').disabled);
    const info = await (await page.request.get(base + '/api/info')).json();
    assert.equal(await page.locator('.nav-item').count(), 2);
    assert.equal(await page.locator('#page-about').count(), 0);
    await page.selectOption('#sample', 'arithmetic');
    const source = await page.locator('#source').inputValue();
    assert.equal(await page.locator('#run').textContent(), '运行词法分析');
    assert.equal(await page.locator('[data-stage="tokens"]').getAttribute('data-state'), 'current');

    hold = true;
    const response = page.waitForResponse(response => response.url() === base + '/api/compile');
    await page.locator('#run').click();
    await page.waitForSelector('[data-stage="tokens"][data-state="running"]');
    assert.equal(await page.locator('#run').isDisabled(), true);
    await page.screenshot({path: path.join(evidence, 'step-running.png'), fullPage: true});
    hold = false; release();
    let result = await (await response).json();
    await page.waitForFunction(() => !document.getElementById('run').disabled);
    assert.equal(result.stage, 'tokens');
    assert.equal(result.ast, null); assert.equal(result.ir, ''); assert.equal(result.execution, null);
    assert.deepEqual(Object.keys(result.artifacts).sort(), ['tokens.json', 'tokens.txt']);
    assert.equal(await page.locator('#tab-ast').isDisabled(), true);
    assert.equal(await page.locator('#tab-tokens').getAttribute('aria-selected'), 'true');
    assert.equal(await page.locator('[data-stage="tokens"] .step-symbol').textContent(), '✓');
    assert.equal(await page.locator('[data-stage="ast"]').getAttribute('data-state'), 'current');
    assert.equal(requests.length, 1);
    await page.locator('#token-search').fill('NUMBER');
    assert.equal(await page.locator('#token-rows tr').count(), 3);
    await page.locator('#token-search').fill('');
    await page.screenshot({path: path.join(evidence, 'step-tokens.png'), fullPage: true});
    let files = await exportFiles('step-tokens.zip');
    assert.equal(files['source.mc'], source); assert.equal(files['ast.json'], undefined); assert.equal(files['source.ll'], undefined);
    results.push('AC02/AC11: first click only produces Token; current/running/check icons; no automatic next request; partial ZIP');

    result = await step('[data-stage="ast"] .pipeline-step');
    assert.equal(result.stage, 'ast'); assert.equal(result.ir, ''); assert.equal(result.execution, null);
    assert.deepEqual(Object.keys(requests[1]), ['session']);
    assert.ok(await page.locator('#ast-svg .ast-node').count() > 5);
    await fitTree();
    assert.equal(await page.locator('[data-stage="ast"] .step-symbol').textContent(), '✓');
    assert.equal(await page.locator('[data-stage="ir"]').getAttribute('data-state'), 'current');
    const editorBox = await page.locator('.editor-panel').boundingBox(), shortcutBox = await page.locator('.shortcut-hint').boundingBox();
    assert.ok(editorBox.y + editorBox.height - shortcutBox.y - shortcutBox.height < 20);
    await page.locator('#toast').waitFor({state: 'hidden'});
    await page.screenshot({path: path.join(evidence, 'step-ast.png'), fullPage: true});
    result = await step();
    assert.equal(result.stage, 'ir'); assert.match(result.ir, /@printf/); assert.equal(result.optimized, ''); assert.equal(result.execution, null);
    assert.equal(await page.locator('#ir-kind option[value="optimized"]').isDisabled(), true);
    assert.equal(await page.locator('#tab-ir').getAttribute('aria-selected'), 'true');
    assert.equal(await page.locator('[data-stage="output"]').getAttribute('data-state'), 'current');
    files = await exportFiles('step-ir.zip');
    assert.equal(files['source.ll'], result.ir); assert.ok(files['ast.html'].includes('<svg'));
    assert.equal(files['stdout.txt'], undefined);
    results.push('AC02/AC11: second click AST, third click IR; earlier artifacts retained; no backend or execution before fourth click');
    if (info.backend) {
      result = await step();
      assert.equal(result.stage, 'output'); assert.equal(result.execution.stdout, '7\n');
      assert.equal(await page.locator('.pipeline li[data-state="done"]').count(), 4);
      assert.equal(await page.locator('#run').textContent(), '重新开始');
      assert.equal(await page.locator('#ir-kind option[value="optimized"]').isDisabled(), false);
      await page.locator('#tab-ir').click();
      await page.selectOption('#ir-kind', 'optimized');
      assert.equal(await page.locator('#ir-code').textContent(), result.optimized);
      for (const optimization of ['0', '2']) {
        await page.selectOption('#sample', 'demo'); await page.selectOption('#optimization', optimization);
        result = await runTo('output');
        assert.equal(result.execution.stdout, '15\n120\n1\n');
      }
      await page.locator('#toast').waitFor({state: 'hidden'});
      await page.screenshot({path: path.join(evidence, 'step-output.png'), fullPage: true});
      results.push('AC04/AC11: fourth click executes; all four icons complete; demo O0/O2 stdout 15,120,1');
    }
    for (const [input, target, code] of [['@', 'tokens', 'L001'], ['int x = 1', 'ast', 'P001'], ['write(missing);', 'ir', 'S001']]) {
      await page.locator('#source').fill(input);
      do {
        const response = page.waitForResponse(response => response.url() === base + '/api/compile');
        await page.locator('#run').click(); result = await (await response).json();
        await page.waitForFunction(() => !document.getElementById('run').disabled);
      } while (result.stage !== target);
      assert.equal(result.diagnostics[0].code, code);
      assert.equal(await page.locator(`[data-stage="${target}"]`).getAttribute('data-state'), 'error');
      assert.ok(await page.locator('#diagnostics').isVisible());
      assert.equal(result.ir, '');
    }
    await page.locator('#source').fill(source);
    assert.equal(await page.locator('#ir-kind').inputValue(), 'ir');
    assert.equal(await page.locator('#result-badge').textContent(), '待运行');
    assert.equal(await page.locator('#download').isDisabled(), true);
    hold = true;
    const oldResponse = page.waitForResponse(response => response.url() === base + '/api/compile');
    await page.locator('#run').click();
    await page.waitForSelector('[data-stage="tokens"][data-state="running"]');
    await page.locator('#source').fill(source + '\n// changed');
    hold = false; release(); await oldResponse;
    await page.waitForFunction(() => !document.getElementById('run').disabled);
    assert.equal(await page.locator('#result-badge').textContent(), '待运行');
    assert.equal(await page.locator('#token-rows tr').count(), 0);
    assert.equal(await page.locator('#run').textContent(), '运行词法分析');
    results.push('AC05/AC11: errors stop at lexical/syntax/IR stage; edit resets flow; in-flight old response discarded');

    await page.locator('.nav-item[data-page="generator"]').click();
    assert.equal(await page.locator('#page-generator .panel').count(), 1);
    assert.equal(await page.locator('.generator-flow,.generator-stats,.generator-report').count(), 0);
    assert.equal(await page.locator('#page-generator a[download]').count(), 2);
    await page.selectOption('#rule-kind', 'grammar'); assert.match(await page.locator('#rule-source').textContent(), /Program/);
    await page.selectOption('#rule-kind', 'lex'); assert.match(await page.locator('#rule-source').textContent(), /IDENT/);
    const generated = page.waitForResponse(response => response.url() === base + '/api/generate');
    await page.locator('#generate').click(); await generated;
    await page.waitForFunction(() => !document.getElementById('generate').disabled);
    assert.equal(await page.locator('#generator-log').textContent(), '已生成');
    const popupPromise = page.waitForEvent('popup'); await page.locator('a[href="/report"]').click();
    const popup = await popupPromise; await popup.waitForLoadState();
    assert.equal(await popup.locator('#action-table').count(), 1); await popup.close();
    for (const filename of ['lexer.py', 'parser.py']) {
      const downloadPromise = page.waitForEvent('download');
      await page.locator(`a[href="/generated/${filename}"]`).click();
      const download = await downloadPromise;
      assert.equal(download.suggestedFilename(), filename);
    }
    await page.screenshot({path: path.join(evidence, 'step-generator.png'), fullPage: true});
    const text = await page.locator('body').textContent();
    for (const phrase of ['演示指南', '真实构造', '本地演示边界', '真正的编译过程', '不止得到答案']) assert.ok(!text.includes(phrase));
    results.push('AC03/AC10/AC12: two pages, no guide, one generator panel, rules switch, generate/report/two downloads work');
    await page.locator('.nav-item[data-page="workbench"]').click();
    assert.equal(await page.locator('#run').textContent(), '运行词法分析');
    await page.selectOption('#sample', 'arithmetic'); await runTo('ast'); await fitTree();
    await page.locator('#tab-ast').focus(); await page.keyboard.press('ArrowLeft');
    assert.equal(await page.locator('#tab-tokens').getAttribute('aria-selected'), 'true');
    await page.keyboard.press('ArrowRight');
    assert.equal(await page.locator('#tab-ast').getAttribute('aria-selected'), 'true');
    await page.setViewportSize({width: 390, height: 844}); await fitTree();
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.screenshot({path: path.join(evidence, 'step-mobile.png'), fullPage: true});
    await page.locator('#source').focus(); await page.keyboard.press('Tab');
    assert.ok((await page.locator('#source').inputValue()).includes('    '));
    results.push('AC01: desktop/mobile, tree fits width and height, keyboard stage tabs and source indent');
    assert.deepEqual(errors, []); assert.deepEqual(external, []);
    results.push('No browser errors or external assets');
    const summary = {date: new Date().toISOString(), browser: await browser.version(), backend: info.backend, checks: results};
    fs.writeFileSync(path.join(evidence, 'step-browser.json'), JSON.stringify(summary, null, 2) + '\n');
    console.log(JSON.stringify(summary, null, 2));
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
