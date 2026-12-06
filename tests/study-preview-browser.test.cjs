'use strict';
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const fs = require('node:fs');
const net = require('node:net');
const os = require('node:os');
const path = require('node:path');
const {chromium} = require(process.env.HOT100_PLAYWRIGHT || '../vscode-extension/vendor/playwright-core');

async function main() {
  const socket = net.createServer();
  await new Promise(resolve => socket.listen(0, '127.0.0.1', resolve));
  const port = socket.address().port;
  await new Promise(resolve => socket.close(resolve));
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'hot100-study-preview-'));
  const server = spawn('python3', ['-u', '-c',
    'import sys, local_server; server = local_server.make_server(int(sys.argv[1]), sys.argv[2]); print("READY"); server.serve_forever()', String(port), dir],
  {cwd:path.join(__dirname, '..'), stdio:['ignore','pipe','inherit']});
  let browser;
  try {
    const ready = await Promise.race([
      once(server.stdout, 'data').then(([out]) => String(out).trim()),
      once(server, 'exit').then(([code]) => {throw Error(`Local server exited with ${code}`);})
    ]);
    assert.equal(ready, 'READY');
    browser = await chromium.launch({headless:true, executablePath:process.env.HOT100_BROWSER || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
    const page = await browser.newPage({timezoneId:'Asia/Shanghai', viewport:{width:1000,height:750}});
    page.setDefaultTimeout(12000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.clock.setFixedTime(new Date('2026-12-31T04:00:00Z'));
    await page.goto(`http://127.0.0.1:${port}/`);
    const study = page.locator('#nav-study');
    const dialog = page.locator('#study-plan-dialog');
    const date = value => dialog.locator(`[data-sp-date="${value}"]`);
    const review = id => dialog.locator(`[data-sp-review="${id}"]`);
    const planned = () => dialog.locator('[data-sp-review]').evaluateAll(elements => elements.map(el => el.dataset.spReview));
    const preview = group => dialog.getByRole('heading', {name:group}).locator('..').locator('[data-sp-problem]').evaluateAll(elements => elements.map(el => el.dataset.spProblem));
    const waitForStudy = () => page.waitForFunction(() => typeof editor !== 'undefined' && !!editor?.instance && typeof document.querySelector('#nav-study')?.onclick === 'function', {timeout:30000});
    await waitForStudy();
    await study.click();
    await page.evaluate(() => {
      state.studySettings.reviewLimit = 3;
      const dates = {1:'2026-12-29',3:'2026-12-31',5:'2027-01-01',15:'2027-01-01',19:'2027-01-02',21:'2026-12-31'};
      state.studyPlan.learned = Object.fromEntries(Object.entries(dates).map(([id,due]) => [id,{first:'2026-12-25',last:'2026-12-25',stage:0,due}]));
      state.studyPlan.events = [{id:'2',date:'2026-12-30',kind:'new'}];
      renderStudy();
    });
    assert.deepEqual(await planned(), ['1','3','21']);
    await date('2026-12-30').click();
    assert.match(await dialog.locator('.sp-tabs').innerText(), /当日记录/);
    await date('2027-01-01').click();
    assert.match(await dialog.locator('.sp-plan-note').innerText(), /预计复习 3 道.*2 道超出上限/);
    assert.deepEqual(await preview(/可能顺延/), ['1','3','21']);
    await dialog.getByRole('button',{name:'下个月'}).click();
    assert.equal(await date('2027-01-02').count(), 0);
    assert.equal(await dialog.locator('[data-sp-review]').count(), 0);
    await dialog.getByRole('button',{name:'回到今天'}).click();
    await review(1).click();
    assert.deepEqual(await planned(), ['3','21']);
    await date('2027-01-01').click();
    assert.deepEqual(await preview(/可能顺延/), ['3','21']);
    assert.deepEqual(await preview(/明天到期/), ['1']);
    await dialog.getByRole('button',{name:'目标设置'}).click();
    await page.locator('#sp-limit').fill('2');
    await page.locator('#sp-save-settings').click();
    assert.match(await dialog.locator('.sp-plan-note').innerText(), /预计复习 2 道/);
    await dialog.getByRole('button',{name:'回到今天'}).click();
    await review(3).click();
    assert.deepEqual(await planned(), []);
    assert.match(await dialog.locator('.sp-plan-note').innerText(), /1 道超出今日上限/);
    await page.evaluate(async () => {
      recordStudy(21, 'test', true);
      if (!await flushDisk()) throw Error('Unable to save study plan');
    });
    await page.clock.setFixedTime(new Date('2027-01-01T04:00:00Z'));
    await page.reload();
    await waitForStudy();
    await study.click();
    assert.deepEqual(await planned(), ['21','1']);
    assert.match(await review(21).locator('..').innerText(), /逾期 1 天/);
    assert.deepEqual(errors, []);
    console.log('study calendar preview, saved daily limit, rollover and overdue order passed');
  } finally {
    if (browser) await browser.close();
    if (server.exitCode === null) {
      const exited = once(server, 'exit');
      server.kill();
      await exited;
    }
    fs.rmSync(dir, {recursive:true});
  }
}
main().catch(error => {console.error(error); process.exitCode = 1;});
