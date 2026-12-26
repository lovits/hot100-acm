import * as vscode from 'vscode';
import * as path from 'path';
import * as fs from 'fs';
import { Hot100Provider } from '../views/hot100Provider';
import { LeetCodeApi } from '../core/leetcodeApi';
import { catalog, catalogById, resolveCatalogProblem, Filters } from './catalog';
import { CodetopSyncService, renderWeeklyReportHtml } from './codetopSync';
import { HEAT_EMOJIS, HEAT_LABELS } from './frequency';
import { dayTasks, emptyPlan, intervalsOf, recordResult, replan, PlanState, addDays } from './studyPlan';
import { localDateStr } from '../utils/studyStats';
import { tryBeginJudge, releaseJudge } from '../judgeFeedback';
import { resolveToolchain } from './toolchain';
import { getExtension, langSlugOfExtension, normalizeLangSlug } from '../utils/languageUtils';
import { selectLanguage } from '../views/languageQuickPick';
import { acmTemplate, cppEditorSource, coreEditorSource } from './codeTemplates';
import {CasePanel} from './casePanel';
import {InputCase,caseFields,seedCases,officialInput} from './caseInputs';
import { renderStudyCalendar } from './studyCalendar';
// Existing six-mode evaluator; it invokes the selected local executables, with no bundled interpreter/compiler.
// eslint-disable-next-line @typescript-eslint/no-require-imports
const {evaluate}=require('../../engine');
// eslint-disable-next-line @typescript-eslint/no-require-imports
const {header}=require('../../c-driver');
export class Enhancements {
    private output=vscode.window.createOutputChannel('Hot100 本机评测');
    private planPanel?: vscode.WebviewPanel;
    private usagePanel?: vscode.WebviewPanel;
    private codetopPanel?: vscode.WebviewPanel;
    private codetopFilters: { collection?: string; heat?: string; company?: string } = {};
    readonly codetopSync: CodetopSyncService;
    readonly casePanel:CasePanel;
    private caseQuestions=new Map<string,any>();
    private tests:Record<string,Record<string,any[]>>;
    private files=new Map<string,string>();
    private codeColumns=new Map<string,vscode.ViewColumn>();
    private readonly positions = new Map<string, vscode.Selection[]>();
    private switching=Promise.resolve();
    private changingEditor=false;
    readonly changed=new vscode.EventEmitter<string>();
    constructor(private context:vscode.ExtensionContext, private provider:Hot100Provider, private api:LeetCodeApi) {
        this.codetopSync=new CodetopSyncService(context);
        context.subscriptions.push(this.codetopSync.onUpdated(()=>{provider.rerender();if(this.codetopPanel)this.renderCodetopPanel();}));
        void this.codetopSync.autoCheck();
        this.tests=JSON.parse(fs.readFileSync(path.join(context.extensionPath,'data/tests.json'),'utf8'));
        this.casePanel=new CasePanel(context,()=>this.caseData(),async(data,cases:InputCase[])=>{
            if(data.acm){
                const result=await this.runLocal(false,data.id,cases.map(c=>({input:c.values[0],output:c.expected||undefined})));
                if(!result)return{error:'已有评测任务正在运行。'};
                if(result.results)result.results=result.results.map((r:any,i:number)=>({...r,ok:cases[i].expected?r.ok:undefined}));
                return result;
            }
            return vscode.commands.executeCommand('hot100Pro.officialCaseTest',{...data,input:cases.map(c=>officialInput(c.values)).join('\n')});
        });
        context.subscriptions.push(vscode.window.registerWebviewViewProvider('hot100-test-cases',this.casePanel));
        context.subscriptions.push(this.output,this.changed);
        context.subscriptions.push(vscode.window.onDidChangeActiveTextEditor(async editor=>{
            if(!editor||this.changingEditor)return;const file=editor.document.uri.fsPath,id=path.basename(file).match(/^(\d+)[_.-]/)?.[1];
            const lang=langSlugOfExtension(path.extname(file).slice(1));
            if(!id||!lang||!catalogById.has(id))return;
            const workspace = vscode.workspace.getWorkspaceFolder(editor.document.uri);
            if (!workspace || !file.startsWith(path.join(workspace.uri.fsPath, 'leetcode') + path.sep)) return;
            const mode=file.replace(/\\/g,'/').includes('/acm/')||path.basename(file).includes('-acm.')?'acm':'core';
            this.codeColumns.set(id,editor.viewColumn||vscode.ViewColumn.One);
            const blank = file.replace(/\\/g,'/').includes('/acm/blank/');
            this.files.set(`${id}:${mode}:${lang}`,file);
            const templateChanged = mode === 'acm' && blank !== this.isBlank(id);
            if (templateChanged) await this.rememberTemplate(id, blank);
            const prior = this.context.workspaceState.get<any>('currentProblem');
            if (String(prior?.questionFrontendId) === id && prior.filePath !== file) {
                await this.context.workspaceState.update('currentProblem', {...prior, filePath:file, lang});
                void this.casePanel.refresh();
            }
            const different=templateChanged||this.mode(id)!==mode||this.language(id)!==lang;
            if(different){await context.globalState.update('enhancedModes',{...this.modeMap,[id]:mode});await this.rememberLanguage(id,lang);this.changed.fire(id);}
            await vscode.commands.executeCommand('setContext','hot100Pro.acmActive',mode==='acm');
        }));
        const command=(name:string,handler:(...args:any[])=>unknown)=>context.subscriptions.push(vscode.commands.registerCommand('hot100Pro.'+name,async(...args)=>{try{return await handler(...args);}catch(e){vscode.window.showErrorMessage(String(e));}}));
        command('usageGuide',()=>this.showUsageGuide());
        command('codetopWeeklyReport',()=>this.showCodetopReport());
        command('refreshCodetop',()=>this.refreshCodetop());
        command('filter',()=>this.chooseFilter()); command('clearFilters',()=>provider.clearEnhancedFilters());
        command('resetPlan',()=>this.resetPlan());command('studyPlan',()=>this.showPlan());command('configurePlan',()=>this.configurePlan());command('includeSolved',()=>this.includeSolved());
        command('localRun',()=>this.runLocal(true));command('localSubmit',()=>this.runLocal(true));command('localCustom',()=>this.casePanel.open());command('testCases',()=>this.casePanel.open());command('caseRunAll',()=>this.casePanel.run(true));
        command('open',async()=>{await vscode.commands.executeCommand('workbench.view.extension.hot100-pro-enhanced');const p=catalog[0];return vscode.commands.executeCommand('hot100Pro.openProblem',{frontendQuestionId:String(p.id),titleSlug:p.url.split('/').filter(Boolean).at(-1),title:p.title});});
        command('confirmReview',async(id:string)=>{if(!dayTasks(this.state,localDateStr(),[],0,this.reviewLimit).reviewIds.includes(String(id)))return;const choice=await vscode.window.showWarningMessage('确认已独立完成这道题的复习？','确认完成');if(choice==='确认完成')await this.record(String(id),true,'manual');});
        context.subscriptions.push(vscode.workspace.onDidChangeConfiguration(e=>{if(e.affectsConfiguration('hot100Pro')){provider.rerender();if(this.planPanel)this.showPlan();}}));
    }
    private isBlank(id:string) {
        return this.context.globalState.get<Record<string, boolean>>('blankACM', {})[id] === true;
    }
    private async rememberTemplate(id:string, blank:boolean) {
        const preferences = this.context.globalState.get<Record<string, boolean>>('blankACM', {});
        await this.context.globalState.update('blankACM', {...preferences, [id]:blank});
    }
    get modeMap():Record<string,string>{return this.context.globalState.get('enhancedModes',{});}
    mode(id:string):'acm'|'core'{return this.modeMap[id]==='core'?'core':'acm';}
    get state():PlanState{return this.context.globalState.get('enhancedPlan',emptyPlan());}
    get reviewLimit():number {return vscode.workspace.getConfiguration('hot100Pro').get<number>('reviewLimit',20);}
    get intervals():number[]{return intervalsOf(vscode.workspace.getConfiguration('hot100Pro').get('reviewIntervals'));}
    language(id:string):string {return this.context.globalState.get<Record<string,string>>('enhancedLanguages',{})[id]||this.context.globalState.get('enhancedLanguage','python3');}
    private async rememberLanguage(id:string,language:string) {
        await this.context.globalState.update('enhancedLanguages',{...this.context.globalState.get<Record<string,string>>('enhancedLanguages',{}),[id]:language});
        await this.context.globalState.update('enhancedLanguage',language);
    }
    codeColumn(id:string):vscode.ViewColumn {
        const prior=this.context.workspaceState.get<any>('currentProblem');
        const groups=vscode.window.tabGroups.all;
        const current=groups.find(group=>group.tabs.some(tab=>tab.input instanceof vscode.TabInputText && tab.input.uri.fsPath===prior?.filePath && String(prior.questionFrontendId)===id));
        if(current)return Math.max(vscode.ViewColumn.Two,current.viewColumn);
        const remembered=this.codeColumns.get(id);
        if(remembered&&groups.some(g=>g.viewColumn===remembered))return Math.max(vscode.ViewColumn.Two,remembered);
        const match=groups.find(group=>group.tabs.some(tab=>tab.input instanceof vscode.TabInputText && path.basename(tab.input.uri.fsPath).startsWith(id+'_')));
        const editor=vscode.window.visibleTextEditors.find(e=>e.document.uri.fsPath===prior?.filePath);
        return Math.max(vscode.ViewColumn.Two,match?.viewColumn||editor?.viewColumn||vscode.ViewColumn.Two);
    }
    async prepare(q:any,root:string,forceMode?:'core'|'acm',forceLanguage?:string,blankTemplate?:boolean) {
        const p=resolveCatalogProblem(String(q.questionFrontendId))||resolveCatalogProblem(q.titleSlug);if(!p)return undefined;
        const id=String(p.id);
        this.caseQuestions.set(id,q);
        const mode=forceMode||this.mode(id),language=normalizeLangSlug(forceLanguage||this.language(id));
        const ext=getExtension(language);if(ext==='txt')throw Error('请选择题目支持的编程语言。');
        const snippet=q.codeSnippets?.find((s:any)=>normalizeLangSlug(s.langSlug)===language)?.code||p.officialTemplates[language];
        if(mode==='core'&&!snippet)throw Error(`该题没有 ${language} 的官方模板，请重新选择语言。`);
        const blank = mode === 'acm' && (blankTemplate ?? this.isBlank(id));
        const folder = vscode.Uri.file(path.join(root, 'leetcode', mode === 'acm' ? 'acm' : '', blank ? 'blank' : ''));
        await vscode.workspace.fs.createDirectory(folder);
        const uri=vscode.Uri.joinPath(folder,`${id}_${p.url.split('/').filter(Boolean).at(-1)}.${ext}`);
        if (language === 'cpp') {
            const includeFolder = vscode.Uri.joinPath(folder, 'bits');
            await vscode.workspace.fs.createDirectory(includeFolder);
            const bundled = path.join(this.context.extensionPath,'runtime/native_judge/include/bits/stdc++.h');
            await this.createOnce(path.join(includeFolder.fsPath, 'stdc++.h'), await fs.promises.readFile(bundled));
        }
        let text = mode === 'core'
            ? (language === 'c' ? header + '\n' : '') + coreEditorSource(snippet, language)
            : blank ? acmTemplate(language, true) : p.acm.template[language] || acmTemplate(language);
        if (language === 'cpp') text = cppEditorSource(text, mode === 'core');
        await this.createOnce(uri.fsPath, text);
        this.files.set(`${id}:${mode}:${language}`,uri.fsPath);
        return {filePath:uri.fsPath,language,mode};
    }
    private async createOnce(file:string, contents:string | Buffer) {
        try {
            await fs.promises.writeFile(file, contents, {flag:'wx'});
        } catch (error) {
            if ((error as NodeJS.ErrnoException).code !== 'EEXIST') throw error;
        }
    }
    switchMode(q:any,mode:'acm'|'core',language?:string,rootFolder?:string,blank?:boolean) {
        const next=this.switching.then(()=>this.activateCode(q,mode,language,rootFolder,blank));
        this.switching=next.then(()=>undefined,()=>undefined);return next;
    }
    private async activateCode(q:any,mode:'acm'|'core',language?:string,rootFolder?:string,blank?:boolean) {
        const p=resolveCatalogProblem(String(q.questionFrontendId))||resolveCatalogProblem(q.titleSlug);
        const id=p?String(p.id):String(q.questionFrontendId),prior=this.context.workspaceState.get<any>('currentProblem');
        const root=prior?.filePath?vscode.workspace.getWorkspaceFolder(vscode.Uri.file(prior.filePath))?.uri.fsPath:undefined;
        const folder=rootFolder||root||vscode.workspace.workspaceFolders?.[0]?.uri.fsPath;
        if(!folder)throw Error('请先打开用于保存代码的工作区文件夹。');
        const column=this.codeColumn(id),selected=await this.prepare(q,folder,mode,language,blank);if(!selected)return;
        this.changingEditor=true;
        try {
            const doc=await vscode.workspace.openTextDocument(vscode.Uri.file(selected.filePath));
            const previous = vscode.window.visibleTextEditors.find(e => e.viewColumn === column);
            if (previous && previous.document !== doc && previous.document.uri.fsPath === prior?.filePath) {
                this.positions.set(previous.document.uri.toString(), [...previous.selections]);
            }
            const target = await vscode.window.showTextDocument(doc,{viewColumn:column,preview:false});
            const positions = this.positions.get(doc.uri.toString());
            if (previous?.document !== doc && positions?.length) {
                target.selections = positions;
                target.revealRange(positions[0], vscode.TextEditorRevealType.InCenterIfOutsideViewport);
            }
            if (mode === 'acm' && blank !== undefined) await this.rememberTemplate(id, blank);
            this.codeColumns.set(id,column);
            await this.context.globalState.update('enhancedModes',{...this.modeMap,[id]:mode});
            await this.rememberLanguage(id,selected.language);
            await this.context.workspaceState.update('currentProblem',{...prior,titleSlug:q.titleSlug,questionId:q.questionId,questionFrontendId:q.questionFrontendId,lang:selected.language,filePath:selected.filePath,testCases:q.exampleTestcases||q.sampleTestCase});
            await vscode.commands.executeCommand('setContext','hot100Pro.acmActive',mode==='acm');
            this.changed.fire(id);
            void this.casePanel.refresh();
        } finally {this.changingEditor=false;}
    }
    async chooseLanguage(q:any,rootFolder?:string){
        const choice=await selectLanguage(q.codeSnippets||[]);
        if(choice)await this.switchMode(q,this.mode(String(q.questionFrontendId)),choice.langSlug,rootFolder);
    }
    refreshPlan() {
        if (this.planPanel) this.showPlan();
    }
    async record(id:string,ok:boolean,source:'test'|'manual'='test',alreadySolved=false) {
        await this.context.globalState.update('enhancedPlan',recordResult(this.state,id,ok,localDateStr(),this.intervals,source,alreadySolved,this.reviewLimit));
        this.provider.rerender();if(this.planPanel)this.showPlan();
    }
    async runLocal(all:boolean,expectedId?:string,customTests?:any[]) {
        if(!vscode.workspace.isTrusted)throw Error('请先信任工作区，再执行本机代码。');
        const current=this.context.workspaceState.get<any>('currentProblem');
        const active=vscode.window.activeTextEditor;
        const candidate=active?.document.uri.scheme==='file'&&!!langSlugOfExtension(path.extname(active.document.uri.fsPath).slice(1))&&(!expectedId||path.basename(active.document.uri.fsPath).startsWith(expectedId+'_'))?active:undefined;
        const editor=candidate||vscode.window.visibleTextEditors.find(e=>e.document.uri.fsPath===current?.filePath);
        const storedFile=expectedId&&String(current?.questionFrontendId)!==expectedId?this.files.get(`${expectedId}:${this.mode(expectedId)}:${this.language(expectedId)}`):current?.filePath;
        const uri=(editor&&(!expectedId||path.basename(editor.document.uri.fsPath).startsWith(expectedId+'_'))?editor.document.uri:undefined)||(storedFile?vscode.Uri.file(storedFile):undefined);
        if(!uri)throw Error('请先打开一道题目的代码文件。');
        const doc=editor?.document.uri.toString()===uri.toString()?editor.document:await vscode.workspace.openTextDocument(uri);

        const match=path.basename(uri.fsPath).match(/^(\d+)[_.-]/);const id=match?.[1],p=id?catalogById.get(id):undefined;
        if(!p||expectedId&&String(p.id)!==expectedId)throw Error('请先打开这道题对应的代码文件。');
        const language=langSlugOfExtension(path.extname(uri.fsPath).slice(1));if(!language)throw Error('无法识别当前语言。');
        const mode=uri.fsPath.replace(/\\/g,'/').includes('/acm/')||path.basename(uri.fsPath).includes('-acm.')?'acm':'core';
        if(mode==='core'&&!['python3','cpp','c'].includes(language))throw Error('核心代码请使用力扣官方测试。');
        if(!tryBeginJudge())return;
        try{
            await doc.save();const tools=await resolveToolchain(language,uri);
            const cases=customTests||this.tests[id!][mode].slice(0,all?undefined:p.acm.examples.length||1);
            this.output.clear();if(!customTests)this.output.show(true);this.output.appendLine(`${p.id}. ${p.title} · ${language} · ${mode==='acm'?'ACM':'核心代码'} · ${customTests?'自定义用例':all?'全部用例':'示例'}`);
            this.output.appendLine(`VS Code 工具链：${Object.values(tools).join(', ')||'系统 PATH 中的解释器/编译器'}`);
            const result:any=await vscode.window.withProgress<any>({location:vscode.ProgressLocation.Notification,title:'Hot100 正在使用本机环境运行'},()=>evaluate(p,language,mode,doc.getText(),cases,tools));
            if(result.error){this.output.appendLine(result.error);if(result.compileError)this.output.appendLine(result.compileError);vscode.window.showErrorMessage('本机评测失败，请查看“Hot100 本机评测”输出。');return result;}
            const passed=result.results.filter((r:any)=>r.ok).length;
            this.output.appendLine(`${passed}/${result.results.length} 通过`);
            result.results.forEach((r:any,i:number)=>this.output.appendLine(`用例 ${i+1}：${r.ok?'通过':JSON.stringify(r)}`));
            if(all&&!customTests){const accepted=result.results.length>0&&passed===result.results.length,alreadySolved=this.provider.isSolved(String(p.id));await this.provider.recordLocalResult(String(p.id),accepted);await this.record(String(p.id),accepted,'test',alreadySolved);}
            if(!customTests)vscode.window.showInformationMessage(`Hot100 ${passed}/${result.results.length} 通过`);return result;
        }finally{releaseJudge();}
    }
    async caseData() {
        const current=this.context.workspaceState.get<any>('currentProblem');if(!current)return undefined;
        const id=String(current.questionFrontendId),p=catalogById.get(id);if(!p)return undefined;
        const active=vscode.window.activeTextEditor?.document.uri.fsPath;
        const filePath=active&&path.basename(active).startsWith(id+'_')?active:current.filePath;
        const acm=filePath.replace(/\\/g,'/').includes('/acm/');
        const q=this.caseQuestions.get(id)||{questionId:current.questionId,titleSlug:current.titleSlug};
        const fields=acm?['标准输入']:caseFields(q,p);
        return {id,key:id+':'+(acm?'acm':'core'),title:p.id+'. '+p.title,acm,fields,q,filePath,lang:langSlugOfExtension(path.extname(filePath).slice(1)),cases:seedCases(q,p,this.tests[id][acm?'acm':'core'],acm)};
    }
    async chooseFilter() {
        const f=this.provider.enhancedFilters;
        const choice=await vscode.window.showQuickPick(['题单（Hot 100 / CodeTop 100）','热度标签','专题','算法标签','公司','难度','完成状态','搜索','仅待复习','清空筛选'],{title:'筛选题库（条件组合生效）'});if(!choice)return;
        if(choice==='清空筛选'){await this.provider.clearEnhancedFilters();return;}
        if(choice==='完成状态'){await vscode.commands.executeCommand('hot100Pro.setStatusFilter');return;}
        if(choice==='搜索'){const value=await vscode.window.showInputBox({title:'搜索题号、题名、别名或标签',value:f.search});if(value!==undefined)await this.provider.setEnhancedFilters({...f,search:value});return;}
        if(choice==='仅待复习'){await this.provider.setEnhancedFilters({...f,due:!f.due});return;}
        if(choice==='题单（Hot 100 / CodeTop 100）'){
            const picks=[
                {label:'全部题库',value:''},
                {label:'LeetCode Hot 100',value:'hot100'},
                {label:'CodeTop 100',value:'codetop100'},
                {label:'双榜重合（Hot 100 ∩ CodeTop 100）',value:'both'}
            ];
            const picked=await vscode.window.showQuickPick(picks,{title:'按题单筛选'});
            if(picked)await this.provider.setEnhancedFilters({...f,collection:picked.value as Filters['collection']});
            return;
        }
        if(choice==='热度标签'){
            const picks=[
                {label:'全部热度',value:''},
                {label:`${HEAT_EMOJIS.blazing} ${HEAT_LABELS.blazing}`,value:'blazing'},
                {label:`${HEAT_EMOJIS.hot} ${HEAT_LABELS.hot}`,value:'hot'},
                {label:'📈 本周飙升',value:'rising'},
                {label:`${HEAT_EMOJIS.warm} ${HEAT_LABELS.warm}`,value:'warm'},
                {label:`${HEAT_EMOJIS.cool} ${HEAT_LABELS.cool}`,value:'cool'}
            ];
            const picked=await vscode.window.showQuickPick(picks,{title:'按热度筛选'});
            if(picked)await this.provider.setEnhancedFilters({...f,heat:picked.value as Filters['heat']});
            return;
        }
        const keys:Record<string,keyof Filters>={'专题':'topic','算法标签':'tag','公司':'company','难度':'difficulty'};const key=keys[choice];
        const values=choice==='专题'?[...new Set(catalog.map(p=>p.topic))]:choice==='算法标签'?[...new Set(catalog.flatMap(p=>p.topicTags))]:choice==='公司'?[...new Set(catalog.flatMap(p=>p.freq.companies.map(c=>c.name)))]:['简单','中等','困难'];
        const selected=await vscode.window.showQuickPick(['全部',...values],{title:choice});if(selected===undefined)return;
        await this.provider.setEnhancedFilters({...f,[key]:selected==='全部'?'':selected});
    }
    async configurePlan() {
        const cfg=vscode.workspace.getConfiguration('hot100Pro');
        const kind=await vscode.window.showQuickPick(['每日新题目标','每日复习上限','复习日期间隔'],{title:'修改学习计划'});if(!kind)return;
        const interval=kind==='复习日期间隔';const key=interval?'reviewIntervals':kind==='每日新题目标'?'dailyGoal':'reviewLimit';
        const raw=await vscode.window.showInputBox({title:kind,value:interval?this.intervals.join(','):String(cfg.get(key,key==='dailyGoal'?5:20)),prompt:interval?'首次完成后的第几天复习，例如 1,2,4,7,15,30':'输入 1–100 的整数，已完成记录保留'});if(raw===undefined)return;
        const value=interval?raw.split(/[,，\s]+/).map(Number):Number(raw);
        if(interval?(JSON.stringify(intervalsOf(value))!==JSON.stringify(value)):(!Number.isInteger(value)||Number(value)<1||Number(value)>100)){throw Error('请输入合法的正整数；复习日期需递增且不超过365天。');}
        await cfg.update(key,value,vscode.ConfigurationTarget.Global);
        if(interval)await this.context.globalState.update('enhancedPlan',replan(this.state,value as number[]));
        this.provider.rerender();this.showPlan();
    }
    async resetPlan() {
        const choice=await vscode.window.showWarningMessage('重置学习计划？将清空全部学习与复习记录、日历和完成进度，从零开始；保留目标设置、题库通过状态、收藏、笔记和代码。此操作无法撤销。',{modal:true},'确认重置');
        if(choice!=='确认重置')return;
        await this.context.globalState.update('enhancedPlan',emptyPlan());
        this.provider.rerender();this.showPlan();
    }
    async includeSolved() {
        const choices=catalog.filter(p=>this.provider.isSolved(String(p.id))&&!this.state.learned[p.id]).map(p=>({label:`${p.id}. ${p.title}`,id:String(p.id)}));
        if(!choices.length){vscode.window.showInformationMessage('已有通过记录均已纳入计划。');return;}
        const selected=await vscode.window.showQuickPick(choices,{canPickMany:true,title:'将已有通过记录纳入复习（从今天开始排期）'});if(!selected?.length)return;
        const state=this.state,today=localDateStr();for(const item of selected)state.learned[item.id]={first:today,last:today,stage:0,due:addDays(today,this.intervals[0])};
        await this.context.globalState.update('enhancedPlan',state);this.provider.rerender();this.showPlan();
    }
    showUsageGuide() {
        if(!this.usagePanel) {
            this.usagePanel=vscode.window.createWebviewPanel('hot100Pro.usageGuide','运行与提交说明',vscode.ViewColumn.Active,{enableScripts:false,localResourceRoots:[]});
            this.context.subscriptions.push(this.usagePanel);
            this.usagePanel.onDidDispose(()=>this.usagePanel=undefined);
            this.usagePanel.webview.html=fs.readFileSync(path.join(this.context.extensionPath,'运行与提交说明.html'),'utf8');
        } else this.usagePanel.reveal();
    }
    showPlan() {
        if(!this.planPanel){this.planPanel=vscode.window.createWebviewPanel('hot100Pro.studyPlan','Hot100 学习计划',vscode.ViewColumn.Active,{enableScripts:true,localResourceRoots:[]});this.planPanel.onDidDispose(()=>this.planPanel=undefined);this.planPanel.webview.onDidReceiveMessage(async m=>{try{
            if(m?.type==='reset')await this.resetPlan();
            if(m?.type==='configure')await this.configurePlan();if(m?.type==='include')await this.includeSolved();
            if((m?.type==='open'||m?.type==='manual')&&catalogById.has(String(m.id))){if(m.type==='manual'){const id=String(m.id),today=localDateStr();if(dayTasks(this.state,today,[],0,this.reviewLimit).reviewIds.includes(id))await this.record(id,true,'manual');}else await this.openId(String(m.id));}
        }catch(e){vscode.window.showErrorMessage(String(e));}});}
        const cfg=vscode.workspace.getConfiguration('hot100Pro'),goal=cfg.get<number>('dailyGoal',5),limit=cfg.get<number>('reviewLimit',20),today=localDateStr();
        this.planPanel.webview.html=renderStudyCalendar({state:this.state,today,goal,limit,intervals:this.intervals,company:this.provider.enhancedFilters.company});
    }

    async refreshCodetop(mode?: 'snapshot' | 'live') {
        const selected = mode || (await vscode.window.showQuickPick([
            { label: '拉取 GitHub 每周快照（推荐）', description: '稳定快速，包含本周增量与公司频次', value: 'snapshot' as const },
            { label: '直连 CodeTop 实时更新', description: '直接查询 codetop.cc 最新全局频次', value: 'live' as const }
        ], { title: '刷新 CodeTop 题目频次' }))?.value;
        if (!selected) return;
        const snap = await vscode.window.withProgress({
            location: vscode.ProgressLocation.Notification,
            title: selected === 'live' ? '正在直连 CodeTop 拉取最新频次…' : '正在拉取每周 CodeTop 频次快照…'
        }, () => selected === 'live' ? this.codetopSync.refreshLiveFromCodetop() : this.codetopSync.refreshFromSnapshot());
        vscode.window.showInformationMessage(`CodeTop 频次已更新（${snap.weekKey}，共 ${snap.trackedCount || catalog.length} 题）。`);
    }
    private renderCodetopPanel() {
        if (!this.codetopPanel) return;
        this.codetopPanel.webview.html = renderWeeklyReportHtml(
            this.codetopSync.currentSnapshot,
            this.codetopSync.currentSourceLabel,
            catalog,
            this.codetopFilters
        );
    }
    showCodetopReport() {
        if (!this.codetopPanel) {
            this.codetopPanel = vscode.window.createWebviewPanel('hot100Pro.codetopReport', '每周 CodeTop 频次', vscode.ViewColumn.Active, { enableScripts: true, localResourceRoots: [] });
            this.context.subscriptions.push(this.codetopPanel);
            this.codetopPanel.onDidDispose(() => this.codetopPanel = undefined);
            this.codetopPanel.webview.onDidReceiveMessage(async m => {
                try {
                    if (m?.type === 'open' && m.id) await this.openId(String(m.id));
                    else if (m?.type === 'refreshSnapshot') await this.refreshCodetop('snapshot');
                    else if (m?.type === 'refreshLive') await this.refreshCodetop('live');
                    else if (m?.type === 'filter') {
                        this.codetopFilters = { collection: m.collection || '', heat: m.heat || '', company: m.company || '' };
                        this.renderCodetopPanel();
                    }
                } catch (e) {
                    vscode.window.showErrorMessage(String(e));
                }
            });
        } else {
            this.codetopPanel.reveal();
        }
        this.renderCodetopPanel();
    }
    async openId(id:string){const p=resolveCatalogProblem(id);if(p)await vscode.commands.executeCommand('hot100Pro.openProblem',{frontendQuestionId:String(p.id),titleSlug:p.url.split('/').filter(Boolean).at(-1),title:p.title});}
    async getQuestion(slug:string){
        try{return await this.api.getQuestionContent(slug);}catch(e){const p=catalog.find(p=>p.url.split('/').filter(Boolean).at(-1)===slug);if(!p)throw e;return{data:{question:{questionId:String(p.id),questionFrontendId:String(p.id),title:p.title,translatedTitle:p.title,titleSlug:slug,difficulty:p.difficulty,translatedContent:p.officialHtml,codeSnippets:Object.entries(p.officialTemplates).map(([langSlug,code])=>({langSlug,lang:langSlug,code})),topicTags:p.topicTags.map(name=>({name,translatedName:name}))}}};}
    }
}
