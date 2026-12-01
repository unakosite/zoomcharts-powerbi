// Synthetic browser checks only; no report, Desktop or conversation writes.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert/strict');
const [python,pw,edge,output]=process.argv.slice(2),repo=path.resolve(__dirname,'..'),dir=path.resolve(output);
if(fs.existsSync(dir))throw new Error('Use a fresh task-owned validation directory');fs.mkdirSync(dir,{recursive:true});
cp.execFileSync(python,['-B','-X','utf8','-c',String.raw`
import sys,importlib.util,json
from pathlib import Path
r,out=map(Path,sys.argv[1:]);s=importlib.util.spec_from_file_location('cards',r/'scripts/render-feature-cards.py');c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
for product in sorted({p for f in c.catalog() for p in f['products']}):(out/(product+'.html')).write_text(c.render(product,mode='gallery'),encoding='utf-8')
s=importlib.util.spec_from_file_location('plans',r/'scripts/render-report-plan.py');p=importlib.util.module_from_spec(s);s.loader.exec_module(p)
plan=json.loads((r/'assets/wireframes/example-plan.json').read_text(encoding='utf-8'))
for page in plan['pages']:
 for panel in page['panels']:
  if panel['kind']=='bar':
   panel.update(treatment='overlap',comparison={'actual_label':'Actual','label':'Target'})
   for row in panel['data']:row['reference_value']=row['value']*1.25
  if panel['kind']=='donut':panel.update(kind='kpi',title='Target attainment',product='Native supporting KPI',unit='Source units',data=[{'label':'Sales','value':95}],context='Source units',comparison_text='95% of target',progress=.95)
(out/'rich-plan.html').write_text(p.render(plan),encoding='utf-8')
`,repo,dir],{cwd:repo,stdio:'inherit',windowsHide:true});
const {chromium}=require(pw);
(async()=>{const browser=await chromium.launch({headless:true,executablePath:edge}),errors=[],results=[];
try{
 for(const width of [360,1024])for(const theme of ['light','dark']){
  const page=await browser.newPage({viewport:{width,height:900},colorScheme:theme});page.on('pageerror',e=>errors.push(String(e)));
  for(const file of fs.readdirSync(dir).filter(x=>x.endsWith('.html')&&x!=='rich-plan.html')){
   await page.goto('file:///'+path.join(dir,file).replaceAll('\\','/'));await page.evaluate(t=>{document.documentElement.style.colorScheme=t;return document.fonts.ready},theme);
   const state=await page.evaluate(()=>({cards:document.querySelectorAll('article').length,empty:[...document.querySelectorAll('.fc-preview svg')].filter(s=>!s.querySelector('path,rect,circle,line,polyline,polygon,image')).length,overflow:document.documentElement.scrollWidth>innerWidth+1,unknown:[...document.querySelectorAll('.fc-needs')].every(e=>!e.textContent.includes('Missing supporting inputs:')),header:document.querySelector('h2').textContent}));
   assert(state.cards>0&&!state.empty&&!state.overflow&&state.unknown,JSON.stringify({file,width,theme,...state}));assert(state.header.startsWith('Explore '));
   if(width===360&&theme==='light')await page.screenshot({path:path.join(dir,file.replace('.html','.png')),fullPage:true});
   results.push({file,width,theme,...state});
  }
  await page.goto('file:///'+path.join(dir,'donut.html').replaceAll('\\','/'));
  await page.locator('[data-pick]').first().click();assert.match(await page.locator('.fc-status').innerText(),/unavailable/);
  await page.evaluate(()=>{window.sent=[];window.openai={sendFollowUpMessage:async p=>window.sent.push(p)}});
  await page.locator('[data-pick]').first().click();const sent=await page.evaluate(()=>window.sent);assert.equal(sent.length,1);assert.match(sent[0].prompt,/does not authorize report changes/);
  await page.evaluate(()=>window.openai.sendFollowUpMessage=async()=>{throw Error('cancelled')});await page.locator('[data-pick]').first().click();assert.match(await page.locator('.fc-status').innerText(),/not sent/);
  await page.goto('file:///'+path.join(dir,'rich-plan.html').replaceAll('\\','/'));
  const marks=await page.locator('[data-comparison-series="reference"]').count();assert(marks>0);assert(await page.locator('[data-kpi-progress]').count()>0);
  const pairs=await page.evaluate(()=>[...document.querySelectorAll('[data-comparison-series="reference"]')].map(r=>{const a=r.nextElementSibling;return {reference: +r.getAttribute('data-value'),actual:+a.getAttribute('data-value'),baseline:r.getAttribute('data-baseline')===a.getAttribute('data-baseline'),ratio:+r.getAttribute('width')/+a.getAttribute('width')}}));
  for(const p of pairs){assert(p.baseline);assert(Math.abs(p.ratio-p.reference/p.actual)<.001);}
  if(width===1024&&theme==='light')await page.screenshot({path:path.join(dir,'rich-plan.png'),fullPage:true});
  await page.close();
 }
 assert.deepEqual(errors,[]);fs.writeFileSync(path.join(dir,'results.json'),JSON.stringify({status:'passed',results,errors},null,2));console.log(JSON.stringify({status:'passed',galleryViews:results.length,output:dir}));
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
