import {test} from 'node:test';
import * as assert from 'node:assert/strict';
import {tomorrowPreview,emptyPlan,recordResult,dayTasks,defaultIntervals,addDays,replan,intervalsOf} from '../enhanced/studyPlan';
import {catalog,catalogById,defaultFilters,matches,frequency} from '../enhanced/catalog';
test('default daily five new questions and cumulative review schedule',()=>{
 let state=emptyPlan();const eligible=Array.from({length:100},(_,i)=>String(i+1));
 for(let day=0;day<5;day++){
  const date=addDays('2026-11-17',day),t=dayTasks(state,date,eligible,5,100);
  assert.equal(t.newIds.length,5);assert.equal(t.reviewIds.length,[0,5,10,10,15][day]);
  for(const id of [...t.newIds,...t.reviewIds])state=recordResult(state,id,true,date,defaultIntervals);
 }
});
test('language/mode repeats on the same day do not count new or review twice',()=>{
 let s=recordResult(emptyPlan(),'1',true,'2026-11-17',defaultIntervals);
 s=recordResult(s,'1',true,'2026-11-17',defaultIntervals);assert.equal(s.events.length,1);
 s=recordResult(s,'1',true,'2026-11-18',defaultIntervals);s=recordResult(s,'1',true,'2026-11-18',defaultIntervals);
 assert.equal(s.events.length,2);assert.equal(s.learned['1'].stage,1);
});
test('early passes and opening a problem cannot complete a scheduled review',()=>{
 const s=recordResult(emptyPlan(),'1',true,'2026-11-17',[2,4]);
 assert.deepEqual(recordResult(s,'1',true,'2026-11-18',[2,4]),s);
 assert.equal(dayTasks(s,'2026-11-18',[],5,20).reviewIds.length,0);
});
test('missed reviews carry forward, cap does not drop tasks, actual completion shifts next due',()=>{
 let s=emptyPlan();for(const id of ['1','2','3'])s=recordResult(s,id,true,'2026-11-17',defaultIntervals);
 const tasks=dayTasks(s,'2026-11-21',[],5,1);assert.equal(tasks.reviewIds.length,1);assert.equal(tasks.dueTotal,3);assert.equal(tasks.overdue,3);
 s=recordResult(s,'1',true,'2026-11-21',defaultIntervals);assert.equal(s.learned['1'].due,'2026-11-22');assert.equal(s.learned['1'].stage,1);
});
test('failure preserves the original due date',()=>{
 let s=recordResult(emptyPlan(),'1',true,'2026-11-17',defaultIntervals);s=recordResult(s,'1',false,'2026-11-18',defaultIntervals);
 assert.equal(s.learned['1'].stage,0);assert.equal(s.learned['1'].due,'2026-11-18');assert.equal(s.events.length,1);
});
test('editing goals and intervals preserves completed events and stage',()=>{
 const s=recordResult(emptyPlan(),'1',true,'2026-11-17',defaultIntervals);
 assert.equal(dayTasks(s,'2026-11-17',['1','2','3','4'],2,10).newIds.length,1);
 const next=replan(s,[2,5,10]);assert.deepEqual(next.events,s.events);assert.equal(next.learned['1'].due,'2026-11-19');
});
test('interval validation and dates cross months and years',()=>{
 for(const input of [[0,2],[2,1],[-1],[],[366]])assert.deepEqual(intervalsOf(input),defaultIntervals);
 assert.equal(addDays('2026-12-31',1),'2027-01-01');assert.equal(addDays('2028-02-28',1),'2028-02-29');
});
test('topic/company/difficulty/status-independent tags compose as an intersection and frequencies match company',()=>{
 const p=catalogById.get('1')!;assert.ok(matches(p,{...defaultFilters,company:'字节跳动',difficulty:'简单',tag:'哈希表'}));
 assert.ok(!matches(p,{...defaultFilters,difficulty:'困难'}));assert.ok(!matches(p,{...defaultFilters,company:'不存在的公司'}));
 assert.equal(frequency(p,'字节跳动'),p.freq.companies.find(c=>c.name==='字节跳动')?.value);assert.equal(frequency(p),p.freq.value);assert.ok(frequency(p)>=306);assert.equal(catalog.length,133);
});
test('legacy solved problems without dates start review, never inflate new-question goals',()=>{
 const state=recordResult(emptyPlan(),'1',true,'2026-11-17',defaultIntervals,'test',true);
 assert.equal(state.events[0].kind,'review');assert.equal(state.learned['1'].due,'2026-11-18');
 const tasks=dayTasks(state,'2026-11-17',['2','3','4','5','6'],5,20);
 assert.equal(tasks.newDone.length,0);assert.equal(tasks.reviewDone.length,1);assert.equal(tasks.newIds.length,5);
});

test('tomorrow across years respects overdue priority, daily cap and actual completion',()=>{
    const today='2026-12-31';
    let plan=emptyPlan();
    for(const id of ['3','1'])plan=recordResult(plan,id,true,'2026-12-30',defaultIntervals);
    plan=recordResult(plan,'21',true,'2026-12-28',defaultIntervals);
    plan=recordResult(plan,'5',true,today,defaultIntervals);
    assert.deepEqual(tomorrowPreview(plan,today,2),{tomorrow:'2027-01-01',carry:['21','1'],due:[],count:2,overflow:2});
    plan=recordResult(plan,'21',true,today,defaultIntervals,'manual',true,1);
    const limited=recordResult(plan,'1',true,today,defaultIntervals,'test',true,1);
    assert.deepEqual(limited,plan);
    assert.deepEqual(dayTasks(plan,today,[],5,1).reviewIds,[]);
    assert.deepEqual(tomorrowPreview(plan,today,3),{tomorrow:'2027-01-01',carry:['1','3'],due:['5'],count:3,overflow:1});
});
