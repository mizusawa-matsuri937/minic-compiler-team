const {chromium} = require('../../out/browser/node_modules/playwright');
const fs = require('node:fs');
const path = require('node:path');
const folder = path.resolve(__dirname, 'evidence');

(async () => {
  const browser = await chromium.launch({channel: 'chrome', headless: true});
  const context = await browser.newContext({viewport: {width: 1040, height: 900}, deviceScaleFactor: 2});
  const records = [];
  try {
    for (const [number, stage, hash, comment] of [
      [7, 'B3', '7cae72d', '阶段 B3彻底完成：生成了独立 parser 和完整前端产物,使 mini-C 前端生成器完整可用'],
      [8, 'C3', '5085609', '此次已经完成了基本的编译器,可以用于演示'],
      [9, 'D3', '38d566b', '完成了所有测试和应有的账号信息,等待收尾']
    ]) {
      const page = await context.newPage();
      const url = `https://github.com/revival-of-hope/minic-compiler/pull/${number}`;
      await page.goto(url, {waitUntil: 'domcontentloaded'});
      await page.waitForFunction(() => Boolean(document.querySelector('relative-time')?.shadowRoot));
      await page.getByRole('heading', {level: 1}).last().waitFor();
      await page.screenshot({path: path.join(folder, `${stage}-overview.png`), clip: {x: 16, y: 170, width: 1008, height: 550}});
      const confirmation = page.getByText(comment, {exact: true});
      await confirmation.scrollIntoViewIfNeeded();
      const commentBox = await confirmation.boundingBox();
      const mergeBox = await page.getByRole('link', {name: hash, exact: true}).last().boundingBox();
      const commentRight = await confirmation.evaluate(element => {
        const box = element.closest('.timeline-comment').getBoundingClientRect();
        return box.right;
      });
      await page.screenshot({path: path.join(folder, `${stage}-merge.png`), clip: {
        x: 16, y: commentBox.y - 62, width: commentRight + 16 - 16,
        height: mergeBox.y + mergeBox.height + 28 - (commentBox.y - 62)
      }});
      const text = await page.locator('body').innerText();
      fs.writeFileSync(path.join(folder, `${stage}-page.txt`), text);
      records.push({stage, number, url, title: await page.title(), date: new Date().toISOString(),
        overview: `${stage}-overview.png`, timeline: `${stage}-merge.png`, confirmation: comment});
      console.log(`${stage}: captured overview and confirmation/merge`);
      await page.close();
    }
    const page = await context.newPage();
    await page.setViewportSize({width: 1040, height: 1080});
    const commits = 'https://github.com/revival-of-hope/minic-compiler/commits/main/';
    await page.goto(commits, {waitUntil: 'domcontentloaded'});
    await page.waitForFunction(() => Boolean(document.querySelector('relative-time')?.shadowRoot));
    await page.getByRole('heading', {name: 'Commits', exact: true}).waitFor();
    await page.screenshot({path: path.join(folder, 'commits.png'), clip: {x: 16, y: 165, width: 1008, height: 870}});
    fs.writeFileSync(path.join(folder, 'commits-page.txt'), await page.locator('body').innerText());
    records.push({url: commits, title: await page.title(), date: new Date().toISOString(), image: 'commits.png'});
    await page.goto('http://127.0.0.1:8080', {waitUntil: 'domcontentloaded'});
    await page.waitForFunction(() => !document.getElementById('run').disabled);
    await page.selectOption('#sample', 'arithmetic');
    async function captureWorkspace(filename) {
      const flow = await page.locator('.pipeline').boundingBox();
      const workspace = await page.locator('.workspace').boundingBox();
      await page.screenshot({path: path.join(folder, filename), clip: {
        x: flow.x, y: flow.y, width: flow.width, height: workspace.y + workspace.height - flow.y
      }});
    }
    async function captureResult(stage) {
      if (stage === 'ast') {
        await page.locator('#ast-canvas').screenshot({path: path.join(folder, 'result-ast.png')});
        await page.locator('.pipeline').screenshot({path: path.join(folder, 'flow.png')});
      } else {
        const box = await page.locator('.result-panel').boundingBox();
        await page.screenshot({path: path.join(folder, `result-${stage}.png`), clip: {
          x: box.x, y: box.y, width: box.width, height: stage === 'output' ? 340 : 510
        }});
      }
    }
    for (const stage of ['tokens', 'ast', 'ir']) {
      const response = page.waitForResponse(response => response.url().endsWith('/api/compile'));
      await page.locator('#run').click();
      const result = await (await response).json();
      if (result.stage !== stage || result.status !== 'ok') throw new Error(JSON.stringify(result));
      await page.waitForFunction(() => !document.getElementById('run').disabled);
      if (stage === 'ast') await page.locator('#tree-fit').click();
      await captureWorkspace(`web-${stage}.png`);
      await captureResult(stage);
    }
    await page.selectOption('#sample', 'demo');
    let result;
    for (let i = 0; i < 4; i++) {
      const response = page.waitForResponse(response => response.url().endsWith('/api/compile'));
      await page.locator('#run').click();
      result = await (await response).json();
      await page.waitForFunction(() => !document.getElementById('run').disabled);
    }
    if (result.execution.stdout !== '15\n120\n1\n') throw new Error('Unexpected demo stdout');
    await captureWorkspace('web-output.png');
    await captureResult('output');
    await page.locator('.nav-item[data-page="generator"]').click();
    await page.locator('#page-generator').screenshot({path: path.join(folder, 'web-generator.png')});
    records.push({url: 'http://127.0.0.1:8080', date: new Date().toISOString(), images: ['web-tokens.png','web-ast.png','web-ir.png','web-output.png','web-generator.png']});
    fs.writeFileSync(path.join(folder, 'captures.json'), JSON.stringify(records, null, 2) + '\n');
    console.log('Commit and web screenshots captured');
  } finally { await browser.close(); }
})().catch(error => {console.error(error); process.exitCode = 1;});
