// Isolated synthetic preview checks; no Power BI or conversation operations.
// node maintenance/test-run14-priorities.cjs <python> <playwright> <edge> <fresh-output-dir>
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert/strict');
const [python,pw,edge,output]=process.argv.slice(2),repo=path.resolve(__dirname,'..'),dir=path.resolve(output);
if(fs.existsSync(dir))throw new Error('Use a fresh task-owned output directory');
fs.mkdirSync(dir,{recursive:true});
cp.execFileSync(python,['-B','-X','utf8','-c',String.raw`
import sys,importlib.util
from pathlib import Path
r,out=map(Path,sys.argv[1:])
s=importlib.util.spec_from_file_location('cards',r/'scripts/render-feature-cards.py')
c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
rows=[('Below',25,40),('Above',120,100),('Equal',50,50),('Zero',0,0)]
for product in ('combo','combo-bar'):
 feature=next(f['id'] for f in c.catalog() if f['preview']=='conditional' and product in f['products'])
 for n,order in enumerate(((0,1,2,3),(1,0,3,2),(3,2,1,0))):
  chosen=[rows[i] for i in order]
  context={'question':'Which target comparison treatment should we use?', 'features':[feature],
   'preview_data':{'unit':'units','rows':[{'label':a,'value':b} for a,b,t in chosen],
                   'reference_values':[t for a,b,t in chosen]}}
  (out/f'{product}-{n}.html').write_text(c.render(product,context),encoding='utf8')
`,repo,dir],{stdio:'pipe'});
const {chromium}=require(pw);
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:edge}),errors=[],cases=[];
 try{
  const page=await browser.newPage();page.on('pageerror',e=>errors.push(e.message));
  for(const product of ['combo','combo-bar'])for(const order of [0,1,2])for(const width of [320,736,1024])for(const theme of ['light','dark']){
   await page.setViewportSize({width,height:1000});await page.emulateMedia({colorScheme:theme,reducedMotion:'reduce'});
   await page.setContent(fs.readFileSync(path.join(dir,`${product}-${order}.html`),'utf8'));
   const actual=await page.locator('[data-rule-result]').evaluateAll(es=>es.map(e=>({label:e.dataset.conditionLabel,
    actual:+e.dataset.actual,target:+e.dataset.reference,result:e.dataset.ruleResult,fill:e.querySelector('rect').getAttribute('fill'),title:e.querySelector('title').textContent})));
   assert.equal(actual.length,4);
   const expected={Below:[25,40,'below','var(--fc-low)'],Above:[120,100,'met','var(--fc-a)'],Equal:[50,50,'met','var(--fc-a)'],Zero:[0,0,'met','var(--fc-a)']};
   for(const mark of actual){assert.deepEqual([mark.actual,mark.target,mark.result,mark.fill],expected[mark.label]);assert.ok(mark.title.includes(`actual ${mark.actual}, target ${mark.target}`));}
   assert.ok((await page.locator('.fc-legend').textContent()).includes('actual < target'));
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
   if(order===1&&width===1024&&theme==='light')await page.screenshot({path:path.join(dir,`${product}-conditional.png`),fullPage:true});
   cases.push({product,order,width,theme,status:'passed'});
  }
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(dir,'results.json'),JSON.stringify({cases,errors,scope:'Synthetic preview behavior only; no live Power BI or native-control validation.'},null,2));
  console.log(JSON.stringify({cases:cases.length,errors,output:dir}));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
