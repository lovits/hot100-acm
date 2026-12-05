'use strict';
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const fs = require('node:fs'), net = require('node:net'), os = require('node:os'), path = require('node:path');
const {chromium} = require(process.env.HOT100_PLAYWRIGHT || '../vscode-extension/vendor/playwright-core');
const root = path.join(__dirname, '..'), sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

async function main() {
  const socket = net.createServer(); await new Promise(resolve => socket.listen(0, '127.0.0.1', resolve));
  const port = socket.address().port; await new Promise(resolve => socket.close(resolve));
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'hot100-cloud-cursor-'));
  const server = spawn('python3', ['-u', 'local_server.py', '--port', String(port), '--data-dir', dir], {cwd:root});
  let browser;
  try {
    for (let i = 0; i < 100; i++) {try {await fetch(`http://127.0.0.1:${port}/api/health`); break;} catch {await sleep(100);}}
    browser = await chromium.launch({headless:true, executablePath:process.env.HOT100_BROWSER || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
    const context = await browser.newContext();
    await context.route('**/api/sync/status', route => route.fulfill({json:{configured:false}}));
    const page = await context.newPage(); const errors=[]; page.on('pageerror', error => errors.push(error.message));
    await page.goto(`http://127.0.0.1:${port}/`);
    await page.waitForFunction(() => typeof editor !== 'undefined' && editor?.instance && current);
    await page.evaluate(() => {
      state.cloudSync = {known:Hot100SyncCore.empty(),revision:0,planEpoch:0,epoch:0,deviceId:'test',outbox:null};
      const base = Array.from({length:120}, (_, i) => `line ${i + 1}`).join('\n');
      editor.setValue(base); editor.instance.focus(); editor.instance.setPosition({lineNumber:80,column:5}); editor.instance.setScrollTop(1300);
      state.cloudSync.known.drafts['1:python3:acm'] = {id:'1',lang:'python3',mode:'acm',code:base,note:null,hash:'base'};
      window.beforeSync = {code:base,view:editor.instance.saveViewState()};
      const remote = base.replace('line 100','remote line 100');
      applyCloud({revision:1,planEpoch:0,changes:[{kind:'draft',entityKey:'1:python3:acm',value:{id:'1',lang:'python3',mode:'acm',code:remote,note:null,hash:'remote'}}]},{drafts:{}});
      window.remoteCode = remote;
    });
    assert.equal(await page.evaluate(() => editor.instance.hasTextFocus()), true);
    assert.equal(await page.evaluate(() => editor.getValue()), await page.evaluate(() => window.beforeSync.code));
    assert.deepEqual(await page.evaluate(() => editor.instance.getPosition().toJSON()), {lineNumber:80,column:5});
    assert.equal(await page.evaluate(() => state.cloudSync.deferredDrafts.length), 1);
    assert.equal(await page.evaluate(() => cloudOperations(Hot100SyncCore.capture(state),state.cloudSync).some(x=>x.kind==='draft'&&x.id==='1')), false);
    const remoteCode = await page.evaluate(() => window.remoteCode);
    assert.equal(await page.evaluate(() => flushDisk()), true);
    await page.reload(); await page.waitForFunction(() => typeof editor !== 'undefined' && editor?.instance && current);
    assert.equal(await page.evaluate(() => state.cloudSync.deferredDrafts.length), 1);
    await page.evaluate(() => {document.activeElement.blur();applyCloud({revision:1,planEpoch:0,changes:[]},{drafts:{}});});
    assert.equal(await page.evaluate(() => editor.getValue()), remoteCode);
    assert.equal(await page.evaluate(() => (state.cloudSync.deferredDrafts||[]).length), 0);

    // A delayed conflict response cannot replace a draft the user is working on.
    const focusedResult=await page.evaluate(() => {
      const prior='base\nmore\nend',local='edited locally\nmore\nend',remote='edited remotely\nmore\nend',key='1:python3:acm';
      editor.setValue(local);editor.instance.focus();editor.instance.setPosition({lineNumber:2,column:3});
      state.cloudSync.known.drafts[key]={id:'1',lang:'python3',mode:'acm',code:prior,note:null,hash:'prior'};
      applyCloud({revision:2,planEpoch:0,changes:[{kind:'draft',entityKey:key,value:{id:'1',lang:'python3',mode:'acm',code:remote,note:null,hash:'remote2'}}]},{drafts:{[key]:{code:local}}});
      return {code:editor.getValue(),position:editor.instance.getPosition().toJSON()};
    });
    assert.equal(focusedResult.code,'edited locally\nmore\nend');
    assert.deepEqual(focusedResult.position,{lineNumber:2,column:3});
    await page.evaluate(() => document.activeElement.blur());
    await page.waitForFunction(() => !editor.instance.hasWidgetFocus());
    const result=await page.evaluate(() => {applyCloud({revision:2,planEpoch:0,changes:[]},{drafts:{}});return {after:editor.getValue(),recovery:state.conflicts.some(c=>c.key==='codes'&&c.value==='edited remotely\nmore\nend'),pending:(state.cloudSync.deferredDrafts||[]).length};});
    assert.equal(result.after,'edited locally\nmore\nend'); assert.equal(result.recovery,true); assert.equal(result.pending,0);
    await page.evaluate(() => {
      const base=Array.from({length:120},(_,i)=>`row ${i+1}`).join('\n'), remote=base.replace('row 100','updated 100');
      editor.setValue(base);editor.instance.focus();editor.instance.setSelection(new monaco.Selection(80,2,80,5));editor.instance.setScrollTop(1200);
      window.viewBefore={selection:editor.instance.getSelection().toJSON(),scroll:editor.instance.getScrollTop()};window.viewRemote=remote;
      state.cloudSync.known.drafts['1:python3:acm']={id:'1',lang:'python3',mode:'acm',code:base,note:null,hash:'v1'};
      document.activeElement.blur();
    });
    await page.waitForFunction(() => !editor.instance.hasWidgetFocus());
    const viewResult=await page.evaluate(() => {applyCloud({revision:3,planEpoch:0,changes:[{kind:'draft',entityKey:'1:python3:acm',value:{id:'1',lang:'python3',mode:'acm',code:window.viewRemote,note:null,hash:'v2'}}]},{drafts:{}});return {before:window.viewBefore,after:{selection:editor.instance.getSelection().toJSON(),scroll:editor.instance.getScrollTop()},updated:editor.getValue()===window.viewRemote};});
    assert.equal(viewResult.updated,true); assert.deepEqual(viewResult.after.selection,viewResult.before.selection);
    assert.equal(viewResult.after.scroll,viewResult.before.scroll);

    // Simulate a cloud request returning after the user has typed more code.
    await page.evaluate(async () => {
      const key='1:python3:acm',base='initial\nsecond line';
      editor.setValue(base);state.cloudSync.known=Hot100SyncCore.capture(state);
      state.cloudSync.known.drafts[key]={id:'1',lang:'python3',mode:'acm',code:base,note:null,hash:'initial'};
      state.cloudSync.revision=0;state.cloudSync.outbox=null;cloudConfigured=true;
      editor.instance.focus();editor.setValue('local sent\nsecond line');
      window.networkStarted=false;
      cloudRequest=async (method,route) => {
        if(method==='POST'&&route==='/v1/sync'){
          window.networkStarted=true;
          return await new Promise(resolve => {window.releaseCloud=()=>resolve({revision:4,planEpoch:0,changes:[{kind:'draft',entityKey:key,value:{id:'1',lang:'python3',mode:'acm',code:'other device\nsecond line',note:null,hash:'other'}}]});});
        }
        if(method==='GET'&&route==='/v1/changes')return {revision:4,planEpoch:0,changes:[]};
        throw Error('unexpected cloud request');
      };
      window.networkSync=runCloudSync();
    });
    await page.waitForFunction(() => window.networkStarted);
    await page.evaluate(() => {editor.instance.setPosition({lineNumber:2,column:7});editor.instance.trigger('test','type',{text:' more'});});
    const typingBeforeReply=await page.evaluate(() => editor.getValue());
    await page.evaluate(() => window.releaseCloud());
    await page.evaluate(() => window.networkSync);
    assert.equal(await page.evaluate(() => editor.getValue()),typingBeforeReply);
    assert.equal(await page.evaluate(() => state.cloudSync.deferredDrafts.length),1);
    await page.evaluate(() => {cloudConfigured=false;document.activeElement.blur();});
    await page.waitForFunction(() => !state.cloudSync.deferredDrafts?.length);
    assert.equal(await page.evaluate(() => editor.getValue()),typingBeforeReply);
    assert.equal(await page.evaluate(() => state.conflicts.some(c=>c.value==='other device\nsecond line')),true);
    const recoverySync=await page.evaluate(async () => {
      cloudConfigured=true;window.sentOperations=[];
      cloudRequest=async(method,route,body)=>{
        if(method==='POST'&&route==='/v1/sync'){
          window.sentOperations.push(...body.operations);
          return {revision:5,planEpoch:0,changes:body.operations.map(op=>({kind:op.kind,entityKey:op.kind==='recovery'?op.recoveryId:`${op.id}:${op.lang}:${op.mode}`,value:op}))};
        }
        if(method==='GET'&&route==='/v1/changes')return {revision:5,planEpoch:0,changes:[]};
        throw Error('unexpected cloud request');
      };
      await runCloudSync();
      return window.sentOperations.map(op=>({kind:op.kind,value:op.value}));
    });
    assert.equal(recoverySync.some(op=>op.kind==='draft'),false);
    assert.ok(recoverySync.some(op=>op.kind==='recovery'&&op.value===typingBeforeReply));
    assert.ok(recoverySync.some(op=>op.kind==='recovery'&&op.value==='other device\nsecond line'));
    const nextEdit=await page.evaluate(async () => {
      window.sentOperations=[];editor.instance.focus();editor.instance.trigger('test','type',{text:' later'});
      const code=editor.getValue();await runCloudSync();
      return {code,operations:window.sentOperations,held:!!state.cloudSync.known.protectedDrafts?.['1:python3:acm'],pending:!!state.cloudSync.deferredDrafts?.length};
    });
    assert.ok(nextEdit.operations.some(op=>op.kind==='draft'&&op.code===nextEdit.code&&op.baseHash==='other'));
    assert.equal(nextEdit.held,false);assert.equal(nextEdit.pending,false);
    assert.deepEqual(errors,[]);console.log('cloud cursor, deferred drafts, restart, conflicts, and position passed');
  } finally {if(browser)await browser.close();server.kill();}
}
main().catch(error=>{console.error(error);process.exitCode=1});
