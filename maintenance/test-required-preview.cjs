// Repository-only headless regression. Synthetic fixtures; no conversation or Power BI writes.
// node maintenance/test-required-preview.cjs <python> <playwright-module> <edge> <artifact-dir>
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),cp=require('node:child_process');
const [python,pw,edge,dirArg]=process.argv.slice(2),dir=path.resolve(dirArg),repo=path.resolve(__dirname,'..');
fs.mkdirSync(dir,{recursive:true});
cp.execFileSync(python,['-B','-X','utf8','-c',String.raw`
import sys,json,importlib.util,base64
from pathlib import Path
r=Path(sys.argv[1]);out=Path(sys.argv[2])
def load(file):
 spec=importlib.util.spec_from_file_location(file,r/'scripts'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
cards=load('render-feature-cards.py');plans=load('render-report-plan.py')
base={'available_data':['edges','entity_id','actual','categories'],'preview_data':{'graph_group_labels':['Sites','Subcontractors'],'graph_node_labels':['Site A','Site B','Vendor A','Vendor B','Vendor C','Vendor D']}}
for stage in ['setup','interactions','layout']:
 context=dict(base,decision_stage=stage,question='Choose Graph '+stage)
 (out/(stage+'.html')).write_text(cards.render('graph',context),encoding='utf8')
plan=json.loads((r/'assets/wireframes/example-graph-plan.json').read_text())
panel=plan['pages'][0]['panels'][0]
image='data:image/png;base64,'+base64.b64encode((r/'assets/examples/graph/silhouette.png').read_bytes()).decode()
for node in panel['nodes']:node['image']=image
(out/'graph.html').write_text(plans.render(plan),encoding='utf8')
plan=json.loads((r/'assets/wireframes/example-plan.json').read_text())
(out/'report.html').write_text(plans.render(plan),encoding='utf8')
`,repo,dir],{stdio:'pipe'});
const {chromium}=require(pw);
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:edge});const errors=[],cases=[];
 try{
  const page=await browser.newPage();page.on('pageerror',e=>errors.push(e.message));
  for(const width of [320,736])for(const theme of ['light','dark']){
   await page.setViewportSize({width,height:900});await page.emulateMedia({colorScheme:theme,reducedMotion:'reduce'});
   for(const [stage,count] of [['setup',3],['interactions',2],['layout',3]]){
    await page.setContent('<style>html{color-scheme:light dark}body{margin:8px}</style>'+fs.readFileSync(path.join(dir,stage+'.html'),'utf8'));
    assert.equal(await page.locator('article[data-feature]').count(),count);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
    if(stage==='setup'){
     assert.equal(await page.locator('[data-feature="graph-group-images"] svg image').count(),6);
     assert.ok((await page.locator('[data-feature="graph-group-images"] svg').textContent()).includes('Sites / Subcontractors'));
    }
    await page.evaluate(()=>{window.sent=[];window.openai={sendFollowUpMessage:async x=>window.sent.push(x)};});
    await page.locator('article button[data-pick]').first().click();
    assert.equal(await page.evaluate(()=>window.sent.length),1);
    assert.ok((await page.evaluate(()=>window.sent[0].prompt)).includes(stage+' decision'));
    await page.screenshot({path:path.join(dir,`${stage}-${width}-${theme}.png`),fullPage:true});
    cases.push({stage,width,theme,status:'passed'});
   }
  }
  for(const width of [736,1024])for(const theme of ['light','dark'])for(const file of ['graph','report']){
   await page.setViewportSize({width,height:900});await page.emulateMedia({colorScheme:theme,reducedMotion:'reduce'});
   await page.setContent('<style>html{color-scheme:light dark}body{margin:8px}</style>'+fs.readFileSync(path.join(dir,file+'.html'),'utf8'));
   await page.waitForFunction(()=>document.querySelector('[data-control="reset"] text')?.getBoundingClientRect().width>0);
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
   const gap=await page.locator('[data-control="reset"]').evaluate(g=>{
    const icon=g.querySelector('[data-reset-icon]').getBoundingClientRect(),text=[...g.querySelectorAll('text')].find(x=>x.textContent==='Reset Filters').getBoundingClientRect();
    return {gap:text.left-icon.right,center:Math.abs((icon.top+icon.bottom-text.top-text.bottom)/2)};
   });
   assert.ok(gap.gap>4,JSON.stringify(gap));assert.ok(gap.center<6,JSON.stringify(gap));
   const floor=await page.locator('svg text').evaluateAll(nodes=>Math.min(...nodes.filter(n=>n.textContent.trim()).map(n=>n.getBoundingClientRect().height)));
   assert.ok(floor>=10.5,`Readable floor failed: ${floor}`);
   if(file==='graph'){
    const size=await page.locator('[data-graph-node] image').first().boundingBox();assert.ok(size.width>=19.5);
   }else{
    await page.locator('[data-page-index="1"]').focus();await page.keyboard.press('Enter');
    assert.ok((await page.locator('svg').getAttribute('aria-label')).includes('Locations'));
   }
   await page.screenshot({path:path.join(dir,`${file}-${width}-${theme}.png`),fullPage:true});
   cases.push({file,width,theme,status:'passed'});
  }
  assert.deepEqual(errors,[]);console.log(JSON.stringify({cases,errors,scope:'Synthetic headless templates and mocked submission only; no live conversation or Power BI acceptance.'},null,2));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
