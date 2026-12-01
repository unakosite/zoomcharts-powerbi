// Synthetic gallery/sketch checks only; no native capture, report writes or real conversation submission.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert/strict');
const [python,pw,edge,output]=process.argv.slice(2),repo=path.resolve(__dirname,'..'),dir=path.resolve(output);
if(fs.existsSync(dir))throw new Error('Use a fresh task-owned validation directory');fs.mkdirSync(dir,{recursive:true});
cp.execFileSync(python,['-B','-X','utf8','-c',String.raw`
import sys,importlib.util
from pathlib import Path
r,out=map(Path,sys.argv[1:]);s=importlib.util.spec_from_file_location('cards',r/'scripts/render-feature-cards.py');c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
for product in sorted({p for f in c.catalog() for p in f['products']}):(out/(product+'.html')).write_text(c.render(product,mode='gallery'),encoding='utf-8')
(out/'planning.html').write_text(c.render('combo',{'features':['actual-target','reference-series'],'report_idea':'Compare actual sales with comparable targets.','question':'How should the target be shown?'}),encoding='utf-8')
(out/'contextual-donut.html').write_text(c.render('donut',{'features':['slice-change','slice-label-backgrounds'],'preview_data':{'unit':'requests','rows':[{'label':'Long customer segment','value':30},{'label':'Other segment','value':70}],'reference_values':[40,60]}},mode='gallery'),encoding='utf-8')
`,repo,dir],{cwd:repo,stdio:'inherit',windowsHide:true});
const {chromium}=require(pw),lucide=fs.readFileSync(path.join(path.dirname(pw),'lucide/dist/cjs/lucide.js'),'utf8');
(async()=>{const browser=await chromium.launch({headless:true,executablePath:edge}),errors=[],results=[],textBounds=[];
try{
 for(const width of [320,736,1024])for(const theme of ['light','dark']){
  const page=await browser.newPage({viewport:{width,height:900},colorScheme:theme});page.on('pageerror',e=>errors.push(String(e)));
  const load=async file=>{await page.goto('file:///'+path.join(dir,file).replaceAll('\\','/'));await page.addScriptTag({content:'(()=>{var exports={};'+lucide+';window.lucide=exports;lucide.createIcons({icons:lucide.icons,attrs:{width:24,height:24}});})();'});await page.evaluate(t=>{document.documentElement.style.colorScheme=t;return document.fonts.ready},theme);};
  for(const file of fs.readdirSync(dir).filter(x=>x.endsWith('.html')&&!['planning.html','contextual-donut.html'].includes(x))){
   await load(file);
   const state=await page.evaluate(()=>({cards:document.querySelectorAll('article').length,empty:[...document.querySelectorAll('.fc-preview>svg')].filter(s=>!s.querySelector('path,rect,circle,line,polyline,polygon,image')).length,overflow:document.documentElement.scrollWidth>innerWidth+1,filterCard:!!document.querySelector('[data-feature="chart-filter"]'),header:document.querySelector('h2').textContent}));
   assert(state.cards>0&&!state.empty&&!state.overflow&&!state.filterCard,JSON.stringify({file,width,theme,...state}));assert(state.header.startsWith('Explore '));
   const bounds=await page.evaluate(()=>[...document.querySelectorAll('.fc-preview>svg text')].flatMap(t=>{const b=t.getBBox(),v=t.ownerSVGElement.viewBox.baseVal;return b.x<v.x-1||b.x+b.width>v.x+v.width+1?[{feature:t.closest('article').dataset.feature,text:t.textContent,x:b.x,width:b.width,view:v.width}]:[]}));
   textBounds.push({file,width,theme,findings:bounds});
   if(file==='donut.html'){
    const checks=await page.evaluate(()=>{
     const kpi=document.querySelector('[data-center-kpi]'),fit=[...kpi.querySelectorAll('text')].every(t=>{const b=t.getBBox();return [[b.x,b.y],[b.x+b.width,b.y],[b.x,b.y+b.height],[b.x+b.width,b.y+b.height]].every(([x,y])=>Math.hypot(x-180,y-123)<=49)});
     const labels=[...document.querySelectorAll('[data-label-background]')].every(r=>{const name=r.parentElement.querySelector('[data-category-name="'+r.dataset.labelBackground+'"] text'),b=r.getBBox(),t=name.getBBox(),v=name.parentElement.nextElementSibling.getBBox();return t.x>=b.x+6&&t.x+t.width<=b.x+b.width-6&&v.y>=b.y+b.height+1;});
     return {fit,labels,icons:document.querySelectorAll('.fc-round-icon svg').length,halfKpi:document.querySelectorAll('[data-feature="donut-half"] .fc-round-kpi').length,referenceBackground:document.querySelectorAll('[data-feature="slice-change"] rect').length,depth:document.querySelectorAll('[data-feature="donut-3d"] [data-depth-layer]').length,drill:document.querySelectorAll('[data-drill-indicator]').length};
    });assert.deepEqual(checks,{fit:true,labels:true,icons:3,halfKpi:0,referenceBackground:0,depth:5,drill:3},JSON.stringify({width,theme,checks}));
    await page.locator('[data-demo-drill]').click();assert.equal(await page.locator('[data-drill-indicator]').count(),0);assert.match(await page.locator('[data-feature="category-drill"] .fc-preview').innerText(),/Laptops/);
    await page.setViewportSize({width:width+1,height:900});assert.equal(await page.locator('[data-drill-indicator]').count(),0);await page.locator('[data-demo-drill]').click();assert.equal(await page.locator('[data-drill-indicator]').count(),3);await page.setViewportSize({width,height:900});
   }
   if(width===736&&theme==='light')await page.screenshot({path:path.join(dir,file.replace('.html','.png')),fullPage:true});
   results.push({file,width,theme,...state});
  }
  await load('donut.html');await page.locator('[data-pick]').first().click();assert.match(await page.locator('.fc-status').innerText(),/unavailable/);
  await page.evaluate(()=>{window.sent=[];window.openai={sendFollowUpMessage:async p=>window.sent.push(p)}});await page.locator('[data-pick]').first().click();assert.match((await page.evaluate(()=>window.sent))[0].prompt,/does not authorize report changes/);
  await page.evaluate(()=>window.openai.sendFollowUpMessage=async()=>{throw Error('cancelled')});await page.locator('[data-pick]').first().click();assert.match(await page.locator('.fc-status').innerText(),/not sent/);
  await load('planning.html');assert.match(await page.locator('h2').innerText(),/Choose/);await page.evaluate(()=>{window.sent=[];window.openai={sendFollowUpMessage:async p=>window.sent.push(p)}});await page.locator('[data-pick]').first().click();assert.match((await page.evaluate(()=>window.sent))[0].prompt,/I choose/);
  await load('contextual-donut.html');assert.match(await page.locator('[data-feature="slice-change"]').innerText(),/25%/);
  await page.close();
 }
 assert.deepEqual(errors,[]);fs.writeFileSync(path.join(dir,'results.json'),JSON.stringify({status:'passed',results,errors,textBounds},null,2));console.log(JSON.stringify({status:'passed',galleryViews:results.length,textOverflowCount:textBounds.reduce((n,x)=>n+x.findings.length,0),output:dir}));
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
