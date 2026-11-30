// Synthetic template behavior only; no Power BI, conversation or report writes.
// node maintenance/test-run12-preview.cjs <python> <playwright> <edge> <fresh-output-dir>
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert/strict');
const [python,pw,edge,output]=process.argv.slice(2),repo=path.resolve(__dirname,'..'),dir=path.resolve(output);
if(fs.existsSync(dir))throw new Error('Use a fresh task-owned output directory');
fs.mkdirSync(dir,{recursive:true});
cp.execFileSync(python,['-B','-X','utf8','-c',String.raw`
import sys,json,importlib.util
from pathlib import Path
r,out=map(Path,sys.argv[1:])
def module(file):
 s=importlib.util.spec_from_file_location(file,r/'scripts'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
plans=module('render-report-plan.py');cards=module('render-feature-cards.py')
p=json.loads((r/'assets/wireframes/example-plan.json').read_text())
t=next(x for x in p['pages'][0]['panels'] if x['kind']=='time')
t.update(treatment='overlap',comparison={'actual_label':'Actual tickets','label':'Forecast tickets'},unit='tickets',info='The reference is allocated by channel only.')
t['data']=[{'label':'Jan','value':24,'reference_value':30},{'label':'Feb','value':36,'reference_value':28}]
d=next(x for x in p['pages'][0]['panels'] if x['kind']=='donut');d['data'][0]['color']='#ff0000'
p['pages'][0]['footer_note']='A necessary source caveat in the footer.'
(out/'wireframe.html').write_text(plans.render(p),encoding='utf8')
context={'features':['actual-target','mixed-series'],'preview_data':{'series_labels':['Actual tickets','Forecast tickets'],'unit':'tickets','rows':[{'label':'Jan','value':24},{'label':'Feb','value':36}],'reference_values':[30,28],'secondary_values':[30,28],'secondary_axis':'shared'}}
# Resolve the catalog ID instead of relying on a caller alias.
context['features'][1]=next(x['id'] for x in cards.catalog() if x['preview']=='mixed' and 'combo' in x['products'])
(out/'cards.html').write_text(cards.render('combo',context),encoding='utf8')
`,repo,dir],{stdio:'pipe'});
const {chromium}=require(pw);
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:edge}),errors=[],cases=[];
 try{
  const page=await browser.newPage();page.on('pageerror',e=>errors.push(e.message));
  for(const width of [736,1024])for(const theme of ['light','dark']){
   await page.setViewportSize({width,height:1000});await page.emulateMedia({colorScheme:theme,reducedMotion:'reduce'});
   await page.setContent('<style>html{color-scheme:light dark}body{margin:8px;background:white}</style>'+fs.readFileSync(path.join(dir,'wireframe.html'),'utf8'));
   assert.equal(await page.locator('#zc-report-plan').evaluate(e=>getComputedStyle(e).filter),'grayscale(1)');
   const marks=await page.locator('[data-comparison-series]').evaluateAll(es=>es.map(e=>({series:e.dataset.comparisonSeries,value:+e.dataset.value,bottom:+e.getAttribute('y')+ +e.getAttribute('height'),height:+e.getAttribute('height'),width:+e.getAttribute('width')})));
   assert.equal(marks.length,4);assert.ok(marks.every(x=>Math.abs(x.bottom-marks[0].bottom)<1e-6));
   assert.ok(Math.abs(marks[0].height/marks[1].height-30/24)<1e-6);assert.ok(marks[0].width>marks[1].width);
   assert.equal(await page.locator('svg text').filter({hasText:'The reference is allocated'}).count(),0);
   await page.locator('[data-info-button]').first().focus();await page.keyboard.press('Enter');
   assert.ok((await page.locator('[data-info]').textContent()).includes('allocated by channel only'));
   assert.equal(await page.locator('[data-info]').isVisible(),true);
   await page.keyboard.press('Escape');assert.equal(await page.locator('[data-info]').isVisible(),false);
   assert.equal(await page.locator('[data-source]').textContent(),'A necessary source caveat in the footer.');
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
   await page.screenshot({path:path.join(dir,`gray-${width}-${theme}.png`),fullPage:true});
   await page.locator('[data-page-index="1"]').focus();await page.keyboard.press('Enter');
   assert.ok((await page.locator('svg').getAttribute('aria-label')).includes('Locations'));
   cases.push({width,theme,scope:'wireframe',status:'passed'});
  }
  await page.setContent(fs.readFileSync(path.join(dir,'cards.html'),'utf8'));
  const text=await page.locator('#zc-feature-gallery').textContent();
  assert.ok(text.includes('Narrow: Actual tickets · Wide: Forecast tickets'));
  assert.ok(text.includes('Shared scale: tickets'));assert.ok(!text.includes('Margin: 0–40%'));
  assert.ok(text.includes('Line/points: Forecast tickets (tickets)'));
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(dir,'results.json'),JSON.stringify({cases,errors,scope:'Synthetic browser behavior; not report/runtime acceptance.'},null,2));
  console.log(JSON.stringify({cases:cases.length,errors}));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
