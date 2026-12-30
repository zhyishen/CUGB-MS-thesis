import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
import {pathToFileURL,fileURLToPath} from 'node:url';
const mod=createRequire(path.join(path.dirname(path.dirname(process.execPath)),'test.mjs')).resolve('@oai/artifact-tool');
const {Workbook,SpreadsheetFile,FileBlob}=await import(pathToFileURL(mod).href);
const base=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),dir=path.join(base,'logs','workbooks');
const length=s=>Array.from(String(s??'')).reduce((a,c)=>a+(c.charCodeAt(0)>255?2:1),0)
const col=i=>i<26?String.fromCharCode(65+i):'A'+String.fromCharCode(65+i-26);
for(const file of (await fs.readdir(dir)).filter(x=>x.endsWith('.json')&&(!process.argv[2]||process.argv.slice(2).includes(x.slice(0,2))))){
 const arr=JSON.parse(await fs.readFile(path.join(dir,file),'utf8')),wb=Workbook.create({defaultFont:"Microsoft YaHei"});
 for(const [k,t] of arr.entries()){
  let sh=wb.worksheets.add(t.name),n=t.data.length,m=t.columns.length,all=sh.getRangeByIndexes(0,0,n+1,m),head=sh.getRangeByIndexes(0,0,1,m);
  sh.showGridLines=false;
  all.values=[t.columns,...t.data];
  let widths=t.columns.map((h,i)=>k===0?[200,750][i]:Math.max(102,Math.min(h==='原文'?520:390,Math.max(length(h)*7.8+31,...t.data.map(r=>typeof r[i]==='string'?length(r[i])*7+21:126)))));
  let heights=t.data.map(r=>Math.min(394,Math.max(...r.map((v,i)=>typeof v==='string'?Math.ceil(length(v)*7.8/(widths[i]-13)):1),1)*20+12))
  if(n){
   const table=sh.tables.add('A1:'+col(m-1)+(n+1),true,'DataSet'+(100+k));table.style='TableStyleLight1';table.showFilterButton=k>0;table.showBandedRows=true;
  }
  all.format.font={name:'Microsoft YaHei',size:10,color:'#183343'};
  all.format.verticalAlignment='center'; all.format.rowHeight=26;
  for(let i=0;i<m;i++){
   let rng=sh.getRangeByIndexes(0,i,n+1,1);rng.format.columnWidthPx=widths[i];
   let h=t.columns[i];
   if(n&&t.floats.includes(i)){
    let vals=t.data.map(x=>x[i]).filter(x=>x!=null)
    let f=vals.every(x=>Number.isInteger(x))?'0':/^(P$|P_|q|BY|精确P|p_|MK_P|.*误差$|.*绝对差$|.*容差$|.*刊减算$|.*_P$)/i.test(h)?'0.0000E+00':'0.000000';
    sh.getRangeByIndexes(1,i,n,1).setNumberFormat(f)
   }
  }
  if(heights.some(x=>x>32)){
    all.format.wrapText=true;
    for(let i=0;i<n;i++)if(heights[i]>32)sh.getRangeByIndexes(i+1,0,1,m).format.rowHeightPx=heights[i];
  }
  head.format.fill='#154757';head.format.font={name:'Microsoft YaHei',bold:true,color:'#FFFFFF',size:11};head.format.rowHeight=33;
  if(!k){let lead=sh.getRangeByIndexes(1,0,n,1);lead.format.font={bold:true,color:'#155A66',size:10};lead.format.fill='#E3F1F1'}
  if(t.name==='问题总账') for(let i=0;i<n;i++)sh.getRangeByIndexes(i+1,0,1,2).format.fill=({A:'#F8D8CB',B:'#F9EBCF',C:'#DCEAF1',D:'#EEEEEE'})[t.data[i][1]]
  sh.freezePanes.freezeRows(1);
 }
 wb.recalculate();
 const filename=path.join(base,file.replace('.json','.xlsx'));
 const out=await SpreadsheetFile.exportXlsx(wb);await out.save(filename);
 console.log('saved',file,arr.length);
 try{let png=await wb.render({sheetName:'阅读说明',range:'A1:B7',scale:1,format:'png'});await fs.writeFile(path.join(dir,file.slice(0,2)+'.png'),new Uint8Array(await png.arrayBuffer()));}catch(err){console.log('png',String(err).slice(0,200))}
 const reopened=await SpreadsheetFile.importXlsx(await FileBlob.load(filename));console.log('check',reopened.worksheets.getItemAt(1).getRange('A1:B2').values);
}

