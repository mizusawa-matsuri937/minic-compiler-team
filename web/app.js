'use strict';

const $ = (id) => document.getElementById(id);
const stages = ['tokens', 'ast', 'ir', 'output'];
const stageNames = {tokens: '词法分析', ast: '语法分析', ir: '生成 IR', output: '编译运行'};
const state = {info: null, result: null, session: null, phase: 0, failed: false, busy: false, runningStage: null, revision: 0, tab: 'tokens', tree: null, scale: 1};
const svgNS = 'http://www.w3.org/2000/svg';
let toastTimer;

function toast(message) {
  $('toast').textContent = message;
  $('toast').hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { $('toast').hidden = true; }, 3500);
}

function escapeHTML(text) {
  return text.replace(/[&<>"']/g, (character) => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[character]));
}

function updateEditor() {
  const source = $('source').value;
  const lines = source.split('\n');
  $('line-numbers').textContent = lines.map((_, index) => index + 1).join('\n') + '\n';
  $('code-highlight').innerHTML = source.replace(/\/\/[^\n]*|\b(?:int|if|else|while|read|write)\b|\b\d+\b|[+*/=<>!-]+|[^+*/=<>!\-\w\s]|[\w\s-]/g, (part) => {
    const text = escapeHTML(part);
    const category = part.startsWith('//') ? 'comment' : /^(int|if|else|while|read|write)$/.test(part) ? 'keyword' : /^\d+$/.test(part) ? 'number' : /^[+*/=<>!-]+$/.test(part) ? 'operator' : '';
    return category ? `<span class="syntax-${category}">${text}</span>` : text;
  }) + '\n';
  const measure = document.createElement('canvas').getContext('2d');
  measure.font = getComputedStyle($('source')).font;
  const width = Math.max(...lines.map((line) => measure.measureText(line.replace(/\t/g, '    ')).width), 100);
  const surface = $('source').parentElement;
  surface.style.minWidth = `${Math.ceil(width + 40)}px`;
  surface.style.minHeight = `${Math.max(340, lines.length * 25 + 40)}px`;
  updatePosition();
}

function updatePosition() {
  const prefix = $('source').value.slice(0, $('source').selectionStart).split('\n');
  $('source-position').textContent = `Ln ${prefix.length}, Col ${prefix[prefix.length - 1].length + 1}`;
}

function resetFlow(message = '点击运行词法分析') {
  state.session = null;
  state.phase = 0;
  state.failed = false;
  clearResults();
  $('result-badge').textContent = '待运行';
  $('result-badge').className = 'result-badge';
  $('result-message').textContent = message;
  $('result-dot').className = 'status-dot';
  switchTab('tokens');
  renderFlow();
}

function markChanged() {
  state.revision += 1;
  resetFlow();
}

function renderFlow() {
  const next = stages[state.phase];
  $('run').textContent = state.failed || !next ? '重新开始' : state.phase === 0 ? '运行词法分析' : `继续：${stageNames[next]}`;
  $('run').disabled = state.busy || !state.info;
  document.querySelectorAll('.pipeline li[data-stage]').forEach((item) => {
    const stage = item.dataset.stage;
    const completed = state.result?.completed.includes(stage);
    const current = stage === next;
    const status = completed ? 'done' : state.runningStage === stage ? 'running' : current && state.failed ? 'error' : current ? 'current' : 'pending';
    item.dataset.state = status;
    item.classList.toggle('completed', completed);
    if (current) item.setAttribute('aria-current', 'step'); else item.removeAttribute('aria-current');
    const icon = item.querySelector('.step-symbol');
    icon.textContent = {done: '✓', running: '', error: '!', current: '▷', pending: icon.dataset.icon}[status];
    item.querySelector('button').disabled = state.busy || (!completed && !(current && !state.failed));
  });
  document.querySelectorAll('[data-tab]').forEach((button) => {
    button.disabled = !state.result || !(state.result.completed.includes(button.dataset.tab) || state.result.stage === button.dataset.tab);
  });
  for (const option of $('ir-kind').options) option.disabled = option.value !== 'ir' && !state.result?.[option.value];
}

function setBusy(busy, message) {
  state.busy = busy;
  $('generate').disabled = busy || !state.info;
  $('reset').disabled = busy;
  $('result-dot').classList.toggle('busy', busy);
  if (message) $('result-message').textContent = message;
  renderFlow();
}

function switchPage(page) {
  document.querySelectorAll('main > .page').forEach((element) => { element.hidden = element.id !== `page-${page}`; });
  document.querySelectorAll('.nav-item').forEach((button) => {
    const active = button.dataset.page === page;
    button.classList.toggle('active', active);
    if (active) button.setAttribute('aria-current', 'page'); else button.removeAttribute('aria-current');
  });
  if (page === 'workbench' && state.tab === 'ast') requestAnimationFrame(() => { if (state.tree) applyScale(state.scale); });
}

function switchTab(tab, focus = false) {
  state.tab = tab;
  document.querySelectorAll('[data-tab]').forEach((button) => {
    const active = button.dataset.tab === tab;
    button.setAttribute('aria-selected', String(active));
    button.tabIndex = active ? 0 : -1;
    $(`view-${button.dataset.tab}`).hidden = !active;
    if (active && focus) button.focus();
  });
  if (tab === 'ast' && state.tree) requestAnimationFrame(() => applyScale(state.scale));
}

function locate(line, col = 1) {
  const lines = $('source').value.split('\n');
  const index = lines.slice(0, Math.max(0, line - 1)).reduce((total, text) => total + text.length + 1, 0) + Math.max(0, col - 1);
  $('source').focus({preventScroll: true});
  $('source').setSelectionRange(index, index + 1);
  $('code-editor').scrollTop = Math.max(0, (line - 1) * 25 - $('code-editor').clientHeight / 3);
  $('code-editor').scrollLeft = Math.max(0, col * 8 - $('code-editor').clientWidth / 2);
  updatePosition();
}

async function api(path, body) {
  const response = await fetch(path, body === undefined ? {} : {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || `请求失败 (${response.status})`);
  return payload;
}

function loadSample() {
  const sample = state.info.samples.find((item) => item.id === $('sample').value);
  $('source').value = sample.source;
  $('stdin').value = sample.stdin;
  $('sample').title = sample.description;
  $('code-editor').scrollTop = 0;
  $('code-editor').scrollLeft = 0;
  markChanged();
  updateEditor();
}

function clearResults() {
  state.result = null;
  state.tree = null;
  $('token-count').textContent = '';
  $('token-search').value = '';
  $('tokens-empty').textContent = '点击运行，查看 Token。';
  $('token-rows').replaceChildren();
  $('tokens-empty').hidden = false;
  $('ast-svg').replaceChildren();
  $('ast-svg').setAttribute('hidden', '');
  $('ast-empty').hidden = false;
  $('ast-description').textContent = '语法树';
  $('ast-empty').querySelector('h3').textContent = '等待语法分析';
  $('ast-empty').querySelector('p').textContent = '继续运行后显示。';
  $('ir-code').textContent = '等待生成 IR。';
  $('ir-kind').value = 'ir';
  $('stdout').textContent = '本次尚未运行。';
  $('stderr').textContent = ''; $('stderr').hidden = true;
  $('exit-code').textContent = '尚未运行';
  $('output-note').textContent = '';
  $('diagnostics').replaceChildren(); $('diagnostics').hidden = true;
  $('download').disabled = true; $('copy-ir').disabled = true;
  $('elapsed').textContent = '';
  for (const id of ['tree-minus', 'tree-fit', 'tree-plus']) $(id).disabled = true;
}

function renderTokens() {
  const tokens = state.result?.tokens || [], query = $('token-search').value.trim().toLowerCase();
  $('token-rows').replaceChildren();
  let visible = 0;
  tokens.forEach((token, index) => {
    if (query && ![token.kind, token.lexeme, token.attr, token.code].join(' ').toLowerCase().includes(query)) return;
    visible += 1;
    const row = document.createElement('tr');
    row.title = '点击定位源码';
    for (const text of [index + 1, token.kind, token.code, token.lexeme, token.attr ?? '—', `${token.line}:${token.col}`]) {
      const cell = document.createElement('td'); cell.textContent = text; cell.title = String(text); row.append(cell);
    }
    row.addEventListener('click', () => locate(token.line, token.col));
    $('token-rows').append(row);
  });
  $('tokens-empty').hidden = visible > 0;
  $('tokens-empty').textContent = query ? '没有匹配的记号，请修改搜索条件。' : '本次没有可展示的记号。';
}

function svgElement(name, attributes = {}, text) {
  const element = document.createElementNS(svgNS, name);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  if (text !== undefined) element.textContent = text;
  return element;
}

function renderTree(tree) {
  if (!tree) {
    $('ast-empty').querySelector('h3').textContent = '未生成语法树';
    $('ast-empty').querySelector('p').textContent = '';
    return;
  }
  const nodes = [], edges = [], pending = [{data: tree, parent: null, field: '', depth: 0}];
  const measure = document.createElement('canvas').getContext('2d'); measure.font = '12px Consolas, monospace';
  while (pending.length) {
    const entry = pending.pop(), data = entry.data;
    const detail = Object.entries(data).filter(([key, value]) => !['type', 'line', 'col'].includes(key) && !key.startsWith('_') && value !== null && typeof value !== 'object').map(([, value]) => String(value)).join(' ');
    const displayed = detail.length > 36 ? detail.slice(0, 33) + '…' : detail;
    const node = {...entry, id: nodes.length, children: [], title: data.type, detail: displayed, fullDetail: detail, width: Math.max(112, measure.measureText(data.type).width + 30, measure.measureText(displayed).width + 28), height: detail ? 54 : 38};
    nodes.push(node);
    if (entry.parent !== null) { nodes[entry.parent].children.push(node.id); edges.push([entry.parent, node.id, entry.field]); }
    const children = [];
    for (const [field, value] of Object.entries(data)) {
      if (value && typeof value === 'object' && !Array.isArray(value) && value.type) children.push({data: value, field});
      else if (Array.isArray(value)) value.forEach((child, index) => { if (child && child.type) children.push({data: child, field: `${field}[${index}]`}); });
    }
    for (const child of children.reverse()) pending.push({...child, parent: node.id, depth: entry.depth + 1});
  }
  $('ast-description').textContent = `${nodes.length} 个节点 · 点击节点定位源码`;
  if (nodes.length > 1500) {
    $('ast-empty').querySelector('h3').textContent = '语法树较大';
    $('ast-empty').querySelector('p').textContent = '超过 1500 个节点，请导出 AST 文本或 HTML 查看完整结果。';
    return;
  }
  for (const node of [...nodes].reverse()) node.span = Math.max(node.width, node.children.reduce((sum, id) => sum + nodes[id].span, 0) + Math.max(0, node.children.length - 1) * 24);
  nodes[0].left = 24;
  for (const node of nodes) {
    node.x = node.left + node.span / 2; node.y = 28 + node.depth * 110;
    const occupied = node.children.reduce((sum, id) => sum + nodes[id].span, 0) + Math.max(0, node.children.length - 1) * 24;
    let cursor = node.left + (node.span - occupied) / 2;
    for (const id of node.children) { nodes[id].left = cursor; cursor += nodes[id].span + 24; }
  }
  const svg = $('ast-svg'); svg.replaceChildren();
  const width = nodes[0].span + 48, height = Math.max(...nodes.map((node) => node.y + node.height)) + 30;
  svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
  for (const [a, b, field] of edges) {
    const start = nodes[a], end = nodes[b], top = start.y + start.height, middle = (top + end.y) / 2;
    svg.append(svgElement('path', {d: `M${start.x},${top} V${middle} H${end.x} V${end.y}`, class: 'ast-edge'}));
    svg.append(svgElement('text', {x: end.x, y: end.y - 10, class: 'ast-edge-label'}, field));
  }
  for (const node of nodes) {
    const group = svgElement('g', {class: `ast-node${['Number', 'Identifier', 'BinaryOp'].includes(node.title) ? ' expression' : ''}`, tabindex: '0', role: 'button', 'aria-label': `${node.title} ${node.fullDetail}，第${node.data.line || 1}行`});
    group.append(svgElement('title', {}, `${node.title} ${node.fullDetail}\n行 ${node.data.line || 1}，列 ${node.data.col || 1}`));
    group.append(svgElement('rect', {x: node.x - node.width / 2, y: node.y, width: node.width, height: node.height, rx: 7}));
    group.append(svgElement('text', {x: node.x, y: node.y + (node.detail ? 21 : 24)}, node.title));
    if (node.detail) group.append(svgElement('text', {x: node.x, y: node.y + 41, class: 'node-detail'}, node.detail));
    group.addEventListener('click', () => locate(node.data.line || 1, node.data.col || 1));
    group.addEventListener('keydown', (event) => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); locate(node.data.line || 1, node.data.col || 1); } });
    svg.append(group);
  }
  state.tree = {width, height, root: nodes[0].x};
  $('ast-empty').hidden = true; svg.removeAttribute('hidden');
  for (const id of ['tree-minus', 'tree-fit', 'tree-plus']) $(id).disabled = false;
  requestAnimationFrame(() => applyScale(Math.min(1, Math.max(.5, $('ast-canvas').clientWidth / 1000))));
}

function applyScale(scale, preserve = false) {
  if (!state.tree || $('view-ast').hidden) return;
  const canvas = $('ast-canvas'), svg = $('ast-svg');
  const old = state.scale;
  const centerX = (canvas.scrollLeft + canvas.clientWidth / 2) / old;
  const centerY = (canvas.scrollTop + canvas.clientHeight / 2) / old;
  state.scale = Math.max(.03, Math.min(2.5, scale));
  svg.setAttribute('width', state.tree.width * state.scale);
  svg.setAttribute('height', state.tree.height * state.scale);
  canvas.scrollLeft = Math.max(0, (preserve ? centerX : state.tree.root) * state.scale - canvas.clientWidth / 2);
  canvas.scrollTop = preserve ? Math.max(0, centerY * state.scale - canvas.clientHeight / 2) : 0;
  $('tree-fit').title = `当前缩放 ${Math.round(state.scale * 100)}%`;
}

function renderIR() {
  const kind = $('ir-kind').value, content = state.result?.[kind];
  $('ir-code').textContent = content || (kind === 'ir' ? '等待生成 IR。' : '编译运行后显示。');
  $('copy-ir').disabled = !content;
}

function renderResult(result) {
  const previousStage = state.result?.stage;
  state.result = result;
  state.session = result.session;
  state.phase = result.completed.length;
  state.failed = result.status !== 'ok';
  $('result-badge').textContent = state.failed ? '已停止' : result.next_stage ? '待继续' : '已完成';
  $('result-badge').className = `result-badge ${state.failed ? 'error' : 'ok'}`;
  $('result-dot').className = `status-dot${state.failed ? ' error' : ''}`;
  $('result-message').textContent = result.message;
  $('elapsed').textContent = `${result.elapsed_ms} ms`;
  $('token-count').textContent = String(result.tokens.length);
  renderTokens();
  switchTab(result.stage);
  if (result.stage === 'ast' && previousStage !== 'ast') renderTree(result.ast);
  renderIR();
  $('download').disabled = false;
  if (result.execution) {
    $('stdout').textContent = result.execution.stdout || '（无输出）';
    $('stderr').textContent = result.execution.stderr;
    $('stderr').hidden = !result.execution.stderr;
    $('exit-code').textContent = result.execution.reason ? '已终止' : `退出码 ${result.execution.returncode}`;
  }
  $('diagnostics').replaceChildren();
  $('diagnostics').hidden = !state.failed;
  for (const diagnostic of result.diagnostics) {
    const button = document.createElement('button'); button.type = 'button';
    const category = {L: '词法', P: '语法', S: '语义'}[diagnostic.code[0]];
    button.textContent = `${category}错误 ${diagnostic.line}:${diagnostic.col}  ${diagnostic.message}`;
    button.addEventListener('click', () => locate(diagnostic.line, diagnostic.col));
    $('diagnostics').append(button);
  }
  if (state.failed && !result.diagnostics.length) {
    const paragraph = document.createElement('p'); paragraph.textContent = result.message; $('diagnostics').append(paragraph);
  }
}

async function advance() {
  if (state.busy || !state.info) return;
  if (state.failed || state.phase === stages.length) resetFlow();
  const revision = state.revision;
  const source = $('source').value, stdin = $('stdin').value;
  state.runningStage = stages[state.phase];
  setBusy(true, `正在${stageNames[state.runningStage]}…`);
  const payload = state.session ? {session: state.session} : {source, stdin, optimization: Number($('optimization').value)};
  try {
    const result = await api('/api/compile', payload);
    if (revision !== state.revision) return;
    state.resultSource = source;
    state.resultStdin = stdin;
    renderResult(result);
  } catch (error) {
    if (revision !== state.revision) return;
    state.failed = true;
    $('result-message').textContent = error.message;
    $('result-badge').textContent = '已停止';
    $('result-badge').className = 'result-badge error';
  } finally {
    state.runningStage = null;
    setBusy(false);
  }
}

function download(name, content, mime = 'text/plain;charset=utf-8') {
  const url = URL.createObjectURL(new Blob([content], {type: mime}));
  const anchor = document.createElement('a'); anchor.href = url; anchor.download = name; anchor.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function zipFiles(files) {
  const encoder = new TextEncoder(), parts = [], central = []; let offset = 0;
  const crc = (bytes) => { let value = 0xffffffff; for (const byte of bytes) { value ^= byte; for (let bit = 0; bit < 8; bit++) value = (value >>> 1) ^ (value & 1 ? 0xedb88320 : 0); } return (value ^ 0xffffffff) >>> 0; };
  for (const [name, text] of Object.entries(files)) {
    const filename = encoder.encode(name), data = encoder.encode(text), checksum = crc(data);
    const header = new Uint8Array(30 + filename.length), view = new DataView(header.buffer);
    view.setUint32(0, 0x04034b50, true); view.setUint16(4, 20, true); view.setUint16(6, 0x0800, true);
    view.setUint16(12, 0x21, true); view.setUint32(14, checksum, true); view.setUint32(18, data.length, true); view.setUint32(22, data.length, true); view.setUint16(26, filename.length, true); header.set(filename, 30);
    const entry = new Uint8Array(46 + filename.length), directory = new DataView(entry.buffer);
    directory.setUint32(0, 0x02014b50, true); directory.setUint16(4, 20, true); directory.setUint16(6, 20, true); directory.setUint16(8, 0x0800, true); directory.setUint16(14, 0x21, true); directory.setUint32(16, checksum, true); directory.setUint32(20, data.length, true); directory.setUint32(24, data.length, true); directory.setUint16(28, filename.length, true); directory.setUint32(42, offset, true); entry.set(filename, 46);
    parts.push(header, data); central.push(entry); offset += header.length + data.length;
  }
  const end = new Uint8Array(22), view = new DataView(end.buffer), centralSize = central.reduce((sum, item) => sum + item.length, 0);
  view.setUint32(0, 0x06054b50, true); view.setUint16(8, central.length, true); view.setUint16(10, central.length, true); view.setUint32(12, centralSize, true); view.setUint32(16, offset, true);
  return new Blob([...parts, ...central, end], {type: 'application/zip'});
}

document.querySelectorAll('[data-page]').forEach((button) => button.addEventListener('click', () => switchPage(button.dataset.page)));
document.querySelectorAll('[data-tab]').forEach((button) => {
  button.addEventListener('click', () => switchTab(button.dataset.tab));
  button.addEventListener('keydown', (event) => {
    if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
    event.preventDefault();
    const tabs = [...document.querySelectorAll('[data-tab]')].filter((tab) => !tab.disabled), index = tabs.indexOf(button);
    const target = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : (index + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
    switchTab(tabs[target].dataset.tab, true);
  });
});
$('source').addEventListener('input', () => { updateEditor(); markChanged(); });
for (const event of ['click', 'keyup', 'select']) $('source').addEventListener(event, updatePosition);
for (const id of ['stdin', 'optimization']) $(id).addEventListener('input', markChanged);
$('source').addEventListener('keydown', (event) => {
  if (event.key === 'Tab') { event.preventDefault(); $('source').setRangeText('    ', $('source').selectionStart, $('source').selectionEnd, 'end'); updateEditor(); markChanged(); }
});
document.addEventListener('keydown', (event) => { if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') { event.preventDefault(); advance(); } });
$('sample').addEventListener('change', loadSample);
$('run').addEventListener('click', advance);
$('reset').addEventListener('click', markChanged);
document.querySelectorAll('.pipeline-step').forEach((button) => button.addEventListener('click', () => {
  const stage = button.parentElement.dataset.stage;
  if (stage === stages[state.phase]) advance(); else switchTab(stage);
}));
$('token-search').addEventListener('input', renderTokens);
$('ir-kind').addEventListener('change', renderIR);
$('copy-ir').addEventListener('click', async () => { try { await navigator.clipboard.writeText($('ir-code').textContent); toast('代码已复制'); } catch { toast('复制未完成，请手动选择代码复制'); } });
$('tree-minus').addEventListener('click', () => applyScale(state.scale / 1.25, true));
$('tree-plus').addEventListener('click', () => applyScale(state.scale * 1.25, true));
$('tree-fit').addEventListener('click', () => {
  if (state.tree) applyScale(Math.min(1, ($('ast-canvas').clientWidth - 20) / state.tree.width,
    ($('ast-canvas').clientHeight - 20) / state.tree.height));
});
$('save-source').addEventListener('click', () => download('source.mc', $('source').value));
$('upload-source').addEventListener('click', () => $('source-file').click());
$('source-file').addEventListener('change', async () => {
  const file = $('source-file').files[0]; if (!file) return;
  if (file.size > 32768) { $('source-file').value = ''; return toast('源码文件最多 32 KiB'); }
  try { $('source').value = await file.text(); markChanged(); updateEditor(); toast(`已打开 ${file.name}`); } catch { toast('文件读取失败，请重试'); }
  $('source-file').value = '';
});
$('download').addEventListener('click', () => {
  const files = {...state.result.artifacts, 'source.mc': state.resultSource, 'stdin.txt': state.resultStdin,
    'result.json': JSON.stringify({...state.result, artifacts: undefined}, null, 2)};
  if (state.result.execution) { files['stdout.txt'] = state.result.execution.stdout; files['stderr.txt'] = state.result.execution.stderr; }
  const blob = zipFiles(files), url = URL.createObjectURL(blob), anchor = document.createElement('a'); anchor.href = url; anchor.download = 'minic-results.zip'; anchor.click(); setTimeout(() => URL.revokeObjectURL(url), 1000); toast('已导出本次源码与编译产物');
});
$('rule-kind').addEventListener('change', () => { $('rule-source').textContent = state.info.rules[$('rule-kind').value]; });
$('generate').addEventListener('click', async () => {
  setBusy(true);
  $('generator-log').textContent = '生成中…';
  try {
    await api('/api/generate', {});
    markChanged();
    $('generator-log').textContent = '已生成';
  } catch (error) {
    $('generator-log').textContent = error.message;
  } finally { setBusy(false); }
});

async function init() {
  try {
    state.info = await api('/api/info');
    $('sample').replaceChildren();
    for (const sample of state.info.samples) { const option = document.createElement('option'); option.value = sample.id; option.textContent = sample.name; $('sample').append(option); }
    $('sample').disabled = false; loadSample();
    $('rule-source').textContent = state.info.rules.lex;
    setBusy(false);
  } catch (error) {
    $('result-message').textContent = error.message;
  }
}
init();
