'use strict';
// C/C++ suggestions come from the current draft only; clangd never sees saved drafts.
function enableCodeHints(instance){
  let lastWarning=0;
  async function query(model,position,kind,token){
    if(!current||!session.token||instance.getModel()!==model)return null;
    const version=model.getVersionId(), document=draftKey(current.id), lang=language();
    if(lang!=='cpp'&&lang!=='c')return null;
    try{
      const response=await fetch('/api/code-hints',{method:'POST',headers:{'Content-Type':'application/json','X-Hot100-Token':session.token},
        body:JSON.stringify({code:model.getValue(),language:lang,document,line:position.lineNumber-1,character:position.column-1,kind})});
      const data=await response.json();
      if(!response.ok)throw new Error(data.error||'代码提示暂不可用');
      if(token.isCancellationRequested||instance.getModel()!==model||model.getVersionId()!==version||!current||draftKey(current.id)!==document)return null;
      return data.result;
    }catch(error){
      if(!token.isCancellationRequested&&Date.now()-lastWarning>60000){lastWarning=Date.now();notify('C/C++ 智能提示暂不可用：'+error.message);}
      return null;
    }
  }
  for(const lang of ['cpp','c']){
    monaco.languages.registerCompletionItemProvider(lang,{
      triggerCharacters:['.',':','>'],
      async provideCompletionItems(model,position,context,token){
        const result=await query(model,position,'completion',token);
        const items=Array.isArray(result)?result:(result?.items||[]);
        const word=model.getWordUntilPosition(position);
        return {suggestions:items.map(item=>{
          const label=typeof item.label==='string'?item.label.trim():item.label?.label?.trim();
          const text=item.textEdit?.newText||item.insertText||label;
          if(!label||!text||/[\n\r]|\$\{?\d/.test(text))return null;
          const r=item.textEdit?.range;
          const range=r&&r.start&&r.end?{startLineNumber:r.start.line+1,startColumn:r.start.character+1,endLineNumber:r.end.line+1,endColumn:r.end.character+1}:
            {startLineNumber:position.lineNumber,endLineNumber:position.lineNumber,startColumn:word.startColumn,endColumn:word.endColumn};
          return {label,kind:monaco.languages.CompletionItemKind.Text,insertText:text,range,
            detail:item.detail||'',documentation:typeof item.documentation==='string'?item.documentation:item.documentation?.value,
            sortText:item.sortText,filterText:item.filterText||label};
        }).filter(Boolean)};
      }
    });
    monaco.languages.registerSignatureHelpProvider(lang,{
      signatureHelpTriggerCharacters:['(',','],
      async provideSignatureHelp(model,position,token){
        const result=await query(model,position,'signature',token);
        if(!result?.signatures?.length)return null;
        return {value:{signatures:result.signatures.map(sig=>({label:sig.label,documentation:typeof sig.documentation==='string'?sig.documentation:sig.documentation?.value,
          parameters:(sig.parameters||[]).map(p=>({label:p.label,documentation:typeof p.documentation==='string'?p.documentation:p.documentation?.value}))})),
          activeSignature:result.activeSignature||0,activeParameter:result.activeParameter||0},dispose(){}};
      }
    });
  }
}
