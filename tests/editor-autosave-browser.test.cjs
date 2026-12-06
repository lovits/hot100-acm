'use strict';
// Uses an isolated local server and Chrome profile; never opens the user's data.
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const fs = require('node:fs');
const net = require('node:net');
const os = require('node:os');
const path = require('node:path');
const {chromium} = require(process.env.HOT100_PLAYWRIGHT || '../vscode-extension/vendor/playwright-core');
const root = path.join(__dirname, '..');
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

async function start() {
  const socket = net.createServer();
  await new Promise(resolve => socket.listen(0, '127.0.0.1', resolve));
  const port = socket.address().port;
  await new Promise(resolve => socket.close(resolve));
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'hot100-editor-save-'));
  const server = spawn('python3', ['-u', 'local_server.py', '--port', String(port), '--data-dir', dir], {cwd:root});
  const origin = `http://127.0.0.1:${port}`;
  for (let i = 0; i < 100; i++) {
    try { await fetch(origin + '/api/health'); break; } catch { await sleep(100); }
  }
  const browser = await chromium.launch({headless:true, executablePath:process.env.HOT100_BROWSER || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
  const context = await browser.newContext();
  await context.route('**/api/sync/status', route => route.fulfill({json:{configured:false}}));
  async function open() {
    const page = await context.newPage();
    await page.goto(origin + '/');
    await page.waitForFunction(() => typeof editor !== 'undefined' && editor?.instance && current);
    await page.evaluate(() => flushDisk());
    return page;
  }
  return {browser,context,server,dir,origin,open};
}

async function ready(page) {
  await page.waitForFunction(() => typeof editor !== 'undefined' && editor?.instance && current);
}

async function checkACMTemplates(page) {
  const toggle = page.locator('#acm-template');
  const language = page.getByRole('combobox', {name:'编程语言'});
  const languageMenu = page.getByRole('listbox', {name:'编程语言选项'});
  const mode = page.locator('#practice-mode');
  const chooseLanguage = async name => {
    await language.click();
    await languageMenu.getByRole('option', {name, exact:true}).click();
    assert.equal(await language.innerText(), name);
  };
  const code = () => page.evaluate(() => editor.getValue());
  const setCode = value => page.evaluate(text => editor.setValue(text), value);
  await page.waitForFunction(() => typeof document.querySelector('#acm-template')?.onclick === 'function');
  assert.equal(await toggle.innerText(), '有输入');
  assert.equal(await mode.innerText(), 'ACM 模式');
  assert.equal(await mode.evaluate(el => el.tagName), 'BUTTON');
  const fontSize = locator => locator.evaluate(el => getComputedStyle(el).fontSize);
  assert.equal(await fontSize(mode), await fontSize(toggle));
  assert.equal(await fontSize(language), await fontSize(toggle));
  const borderColor = () => toggle.evaluate(el => getComputedStyle(el).borderTopColor);
  const transparent = 'rgba(0, 0, 0, 0)';
  await page.mouse.move(0, 0);
  assert.equal(await borderColor(), transparent);
  await toggle.hover();
  assert.notEqual(await borderColor(), transparent);
  const hover = locator => locator.evaluate(el => {
    const style = getComputedStyle(el);
    return [style.borderTopColor, style.backgroundColor, style.color];
  });
  const hoverStyle = await hover(toggle);
  await mode.hover();
  assert.deepEqual(await hover(mode), hoverStyle);
  await language.hover();
  assert.deepEqual(await hover(language), hoverStyle);
  await page.mouse.move(0, 0);
  await mode.focus();
  await page.keyboard.press('Tab');
  assert.equal(await toggle.evaluate(el => el.matches(':focus-visible')), true);
  assert.notEqual(await borderColor(), transparent);
  const originalDraft = '# original draft\n' + await code();
  await setCode(originalDraft);
  await page.evaluate(() => {caseRows = [['13\n']]; caseIndex = 0; saveCases(); renderCases();});
  await toggle.click();
  assert.equal(await toggle.innerText(), '无输入');
  await page.mouse.move(0, 0);
  assert.equal(await borderColor(), transparent);
  assert.match(await code(), /^def main\(\):\n    pass/);
  assert.equal(await page.evaluate(() => visibleTests()[0].input), '13\n');

  const pythonDraft = 'value = int(input())\nprint(value + 1)\n';
  await setCode(pythonDraft);
  await mode.click();
  assert.equal(await mode.innerText(), '核心代码模式');
  assert.equal(await toggle.isVisible(), false);
  const coreDraft = '// core draft\n' + await code();
  await setCode(coreDraft);
  await mode.press('Enter');
  assert.equal(await mode.innerText(), 'ACM 模式');
  assert.equal(await code(), pythonDraft);
  assert.equal(await page.evaluate(() => visibleTests()[0].input), '13\n');
  await mode.click();
  assert.equal(await code(), coreDraft);
  await mode.click();
  await toggle.click();
  assert.equal(await code(), originalDraft);
  await toggle.click();
  assert.equal(await code(), pythonDraft);
  assert.equal(await page.evaluate(() => flushDisk()), true);
  await page.reload(); await ready(page);
  await page.waitForFunction(() => typeof document.querySelector('#acm-template')?.onclick === 'function');
  assert.equal(await toggle.innerText(), '无输入');
  assert.equal(await code(), pythonDraft);

  const programs = [
    ['python3', /^value/, pythonDraft],
    ['cpp', /^#include <bits\/stdc\+\+\.h>\nusing namespace std;\n\nint main\(\) \{\n    ios::sync_with_stdio\(false\);\n    cin.tie\(nullptr\);/, template => template.replace('    // 在这里读入、处理并输出', '    int n;\n    cin >> n;\n    vector<int> values{n + 1};\n    cout << values.front();')],
    ['c', /#include <stdio.h>\n\nint main\(void\)/, '#include <stdio.h>\nint main(void) { int n; scanf("%d", &n); printf("%d", n+1); }\n'],
  ];
  await language.press('ArrowDown');
  assert.equal(await languageMenu.isVisible(), true);
  assert.equal(await languageMenu.getByRole('option', {name:'Python',exact:true}).getAttribute('aria-selected'), 'true');
  assert.equal(await fontSize(languageMenu), await fontSize(language));
  await language.press('ArrowDown');
  await language.press('Enter');
  assert.equal(await language.innerText(), 'C++');
  assert.equal(await languageMenu.isVisible(), false);
  await mode.click();
  assert.equal(await mode.innerText(), '核心代码模式');
  await mode.click();
  await chooseLanguage('Python');
  for (const [lang, startingCode, program] of programs) {
    await chooseLanguage({python3:'Python',cpp:'C++',c:'C'}[lang]);
    assert.equal(await mode.isDisabled(), lang === 'c');
    const template = await code();
    assert.match(template, startingCode);
    if (lang === 'cpp') assert.equal(template.match(/^#include\b/gm)?.length, 1);
    await setCode(typeof program === 'function' ? program(template) : program);
    await page.evaluate(() => {caseRows = [['13\n']]; caseIndex = 0; saveCases(); renderCases();});
    await page.locator('#run').click();
    await page.waitForFunction(() => !activeJob && results !== null, null, {timeout:45000});
    assert.deepEqual(await page.evaluate(() => results.items.map(item => ({pass:item.pass, output:item.output?.trim()}))), [{pass:true,output:'14'}], lang);
  }
  await chooseLanguage('Python');
  assert.equal(await code(), pythonDraft);
  await toggle.click();
  assert.equal(await code(), originalDraft);
}

async function main() {
  const t = await start();
  try {
    const page = await t.open();
    await page.route('**/api/progress', route => route.abort());
    const original = await page.evaluate(() => editor.getValue());
    await page.evaluate(() => {
      const set = Storage.prototype.setItem;
      Storage.prototype.setItem = function(key, value) {
        if (key.startsWith('hot100-acm-v1') || key.startsWith('hot100-pending')) throw Error('simulated full browser storage');
        return set.call(this, key, value);
      };
      editor.instance.trigger('test', 'type', {text:'journal-recovery'});
    });
    assert.equal(await page.evaluate(() => Object.keys(localStorage).some(k => k.startsWith('hot100-editor-journal:'))), true);
    await page.reload(); await ready(page);
    assert.equal(await page.evaluate(() => editor.getValue()), 'journal-recovery' + original);
    await page.unroute('**/api/progress');
    assert.equal(await page.evaluate(() => flushDisk()), true);
    await page.reload(); await ready(page);
    assert.equal(await page.evaluate(() => editor.getValue()), 'journal-recovery' + original);

    // A concurrent saved version stays current; the unsaved edit remains recoverable.
    const other = await t.open();
    await page.route('**/api/progress', route => route.abort());
    await page.evaluate(() => {
      const set = Storage.prototype.setItem;
      Storage.prototype.setItem = function(key, value) {
        if (key.startsWith('hot100-acm-v1') || key.startsWith('hot100-pending')) throw Error('simulated full browser storage');
        return set.call(this, key, value);
      };
      editor.instance.trigger('test', 'type', {text:'unsaved-local-'});
    });
    const unsaved = await page.evaluate(() => editor.getValue());
    await other.evaluate(() => editor.setValue('saved-on-other-tab'));
    assert.equal(await other.evaluate(() => flushDisk()), true);
    await page.reload(); await ready(page);
    assert.equal(await page.evaluate(() => editor.getValue()), 'saved-on-other-tab');
    assert.equal(await page.evaluate(value => state.conflicts.some(c => c.key === 'codes' && c.value === value), unsaved), true);
    await page.unroute('**/api/progress');
    assert.equal(await page.evaluate(() => flushDisk()), true);
    await other.close();

    // An edit made while an earlier save is in flight must not lose its journal.
    let release, entered;
    const blocked = new Promise(resolve => release = resolve), arrived = new Promise(resolve => entered = resolve);
    let first = true;
    await page.route('**/api/progress', async route => {
      if (first) {first = false; entered(); await blocked;}
      await route.continue();
    });
    await page.evaluate(() => editor.instance.trigger('test', 'type', {text:'first-'}));
    const saving = page.evaluate(() => flushDisk());
    await arrived;
    await page.evaluate(() => editor.instance.trigger('test', 'type', {text:'second-'}));
    const expected = await page.evaluate(() => editor.getValue());
    release(); assert.equal(await saving, true);
    await page.unroute('**/api/progress');
    await page.reload(); await ready(page);
    assert.equal(await page.evaluate(() => editor.getValue()), expected);

    await page.route('**/api/progress', route => route.abort());
    await page.evaluate(() => {
      window.originalStorageSetItem = Storage.prototype.setItem;
      Storage.prototype.setItem = function() { throw Error('storage full'); };
      editor.instance.trigger('test', 'type', {text:'cannot-save-'});
    });
    await page.waitForFunction(() => document.querySelector('#save-state').textContent.includes('保存失败'));
    await page.evaluate(() => {Storage.prototype.setItem = window.originalStorageSetItem;});
    await page.unroute('**/api/progress');
    assert.equal(await page.evaluate(() => flushDisk()), true);
    assert.equal(await page.evaluate(() => editor.getValue().includes('cannot-save-')), true);
    await page.evaluate(async () => {
      state.localEpoch++; state.codes = {}; persist(); await flushDisk();
      localStorage.setItem('hot100-editor-journal:older-tab', JSON.stringify({directory:session.directory,epoch:state.localEpoch-1,entries:{'1':{base:null,code:'stale-before-reset',time:1}}}));
    });
    await page.reload(); await ready(page);
    assert.notEqual(await page.evaluate(() => editor.getValue()), 'stale-before-reset');
    assert.equal(await page.evaluate(() => state.conflicts.some(c => c.value === 'stale-before-reset')), false);
    await checkACMTemplates(page);
    console.log('editor journal recovery, full storage, concurrent conflicts, and in-flight edits passed');
    console.log('ACM template switch, separate drafts, shared stdin and three language runs passed');
  } finally {
    await t.browser.close();
    if (t.server.exitCode === null) t.server.kill();
  }
}
main().catch(error => {console.error(error); process.exitCode = 1;});
