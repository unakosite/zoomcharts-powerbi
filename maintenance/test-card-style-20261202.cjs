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
    assert.equal(await page.locator('[data-demo-drill]').count(),0);
    await page.setViewportSize({width:width+1,height:900});assert.equal(await page.locator('[data-drill-indicator]').count(),3);await page.setViewportSize({width,height:900});
   }
   if(file==='pie.html'){
    const pie=await page.evaluate(()=>({ids:[...document.querySelectorAll('article')].map(e=>e.dataset.feature),kpi:document.querySelectorAll('[data-center-kpi]').length,half:[...document.querySelectorAll('[data-half-slice]')].map(p=>p.getAttribute('d')),depth:document.querySelectorAll('[data-feature="pie-3d"] [data-depth-layer]').length,arcs:document.querySelectorAll('[data-drill-indicator]').length,icons:document.querySelectorAll('.fc-round-icon svg').length,separators:[...document.querySelectorAll('[data-slice]')].every(p=>p.getAttribute('stroke-width')==='1.25')}));
    assert.deepEqual(pie.ids,['category-drill','slice-change','slice-label-backgrounds','slice-icons','pie-half','pie-3d']);assert.equal(pie.kpi,0);assert.equal(pie.half.length,3);assert(pie.half.every(p=>p.startsWith('M180,165 L')&&p.includes('A82,82')));assert.equal(pie.depth,5);assert.equal(pie.arcs,3);assert.equal(pie.icons,3);assert(pie.separators);
   }
   if(['combo.html','combo-bar.html'].includes(file)){
    const combo=await page.evaluate(()=>({count:document.querySelectorAll('article').length,cursor:document.querySelectorAll('[data-click-cue] svg').length,segments:document.querySelectorAll('[data-reference-segment]').length,connectedReference:document.querySelectorAll('[data-feature="reference-series"] polyline').length,markerLines:document.querySelectorAll('[data-feature="lollipop-reference"] line').length,markers:document.querySelectorAll('[data-reference-marker]').length,area:document.querySelectorAll('[data-area-series]').length,duplicates:document.querySelectorAll('[data-feature="series-colors"],[data-feature="multiple-series"]').length,grayscale:[...document.querySelectorAll('[data-feature="category-emphasis"] [data-actual]')].every(p=>{const c=getComputedStyle(p).fill;const m=c.match(/rgb\((\d+), (\d+), (\d+)\)/);return m&&m[1]===m[2]&&m[2]===m[3]||c.includes('52, 56, 62')||c.includes('213, 216, 220')||c.includes('80, 85, 94')||c.includes('238, 238, 239');})}));
    assert.equal(combo.count,9);assert.equal(combo.cursor,1);assert.equal(combo.segments,3);assert.equal(combo.connectedReference,0);assert.equal(combo.markerLines,0);assert.equal(combo.markers,3);assert.equal(combo.area,1);assert.equal(combo.duplicates,0);assert(combo.grayscale);
   }
   if(file==='line.html'){
    const lineState=await page.evaluate(()=>({ids:[...document.querySelectorAll('article')].map(e=>e.dataset.feature),title:document.querySelector('[data-feature="category-drill"] h3').textContent,cursor:document.querySelectorAll('[data-point-click] svg').length,points:document.querySelectorAll('[data-feature="category-drill"] .fc-preview>svg>circle').length,area:document.querySelectorAll('.fc-preview polygon').length}));
    assert.deepEqual(lineState.ids,['category-drill','threshold','multiple-series','line-patterns']);assert.equal(lineState.title,'Drill down on click');assert.equal(lineState.cursor,1);assert.equal(lineState.points,4);assert.equal(lineState.area,0);
   }
   if(['scatter.html','bubble.html'].includes(file)){
    const pointState=await page.evaluate(()=>({count:document.querySelectorAll('article').length,cursor:document.querySelectorAll('[data-scatter-click] svg,[data-bubble-click] svg').length,thresholds:document.querySelectorAll('[data-threshold]').length,outlier:document.querySelectorAll('[data-feature="point-context"]').length,shapes:[...new Set([...document.querySelectorAll('[data-group]')].map(e=>e.tagName))].sort(),radii:[...new Set([...document.querySelectorAll('[data-feature="point-thresholds"] .fc-preview circle')].map(c=>c.getAttribute('r')))].length,caption:document.querySelector('[data-feature="point-thresholds"] .fc-legend').textContent}));
    assert.equal(pointState.count,file==='scatter.html'?6:7);assert.equal(pointState.cursor,1);assert.equal(pointState.thresholds,2);assert.equal(pointState.outlier,0);assert.deepEqual(pointState.shapes,['circle','polygon','rect']);assert.equal(pointState.radii,file==='scatter.html'?1:5);if(file==='bubble.html')assert.match(pointState.caption,/Bubble area/);
   }
   if(file==='graph.html'){
    const graph=await page.evaluate(()=>({count:document.querySelectorAll('article').length,auras:document.querySelectorAll('[data-cluster-aura]').length,forward:document.querySelectorAll('[data-directed-link="A-B"][marker-end]').length,reverse:document.querySelectorAll('[data-directed-link="B-A"][marker-end]').length,radial:document.querySelectorAll('[data-radial-fans] circle').length,portraits:document.querySelectorAll('[data-person-card] image').length,padded:[...document.querySelectorAll('[data-person-card] rect')].every(r=>+r.getAttribute('x')>=26&&+r.getAttribute('x')+ +r.getAttribute('width')<=334),initial:document.querySelector('[data-feature="graph-full"] h3').textContent,images:new Set([...document.querySelectorAll('[data-feature="graph-group-images"] image')].map(e=>e.getAttribute('href'))).size}));
    assert.deepEqual(graph,{count:16,auras:2,forward:2,reverse:1,radial:15,portraits:6,padded:true,initial:'Open the full network on initial load',images:2});
    const additions=await page.evaluate(()=>({pills:document.querySelectorAll('[data-graph-text] rect[rx="17"]').length,textImages:document.querySelectorAll('[data-graph-text] image').length,labels:document.querySelectorAll('[data-feature="graph-link-labels"] [data-link-label-background][rx="5"]').length,big:document.querySelectorAll('[data-graph-big-data] circle').length,sizes:new Set([...document.querySelectorAll('[data-feature="graph-size"] circle')].map(e=>e.getAttribute('r'))).size}));
    assert.deepEqual(additions,{pills:6,textImages:0,labels:5,big:25,sizes:5});
   }
   if(file==='network.html'){
    const network=await page.evaluate(()=>({count:document.querySelectorAll('article').length,layouts:document.querySelectorAll('article[data-feature^="network-layout-"]').length,textImages:document.querySelectorAll('[data-network-text] image').length,textPills:[...document.querySelectorAll('[data-network-text] rect')].map(e=>[+e.getAttribute('height'),+e.getAttribute('rx')]),labels:document.querySelectorAll('[data-link-label-background][rx="5"]').length,images:new Set([...document.querySelectorAll('[data-network-image]')].map(e=>e.getAttribute('href'))).size,shapes:[...new Set([...document.querySelectorAll('[data-network-shape]')].map(e=>e.dataset.networkShape))].sort(),removed:document.querySelectorAll('[data-feature="network-paths"],[data-feature="network-direction"],[data-feature="network-layout-packed"]').length}));
    assert.deepEqual(network,{count:11,layouts:5,textImages:0,textPills:Array(6).fill([34,17]),labels:5,images:3,shapes:['circle','droplet','rectangle'],removed:0});
   }
   if(file==='map.html'){
    const map=await page.evaluate(()=>({count:document.querySelectorAll('article').length,baseCount:document.querySelectorAll('[data-western-europe]').length,outlines:new Set([...document.querySelectorAll('[data-western-europe]')].map(e=>[...e.querySelectorAll('[data-country]')].map(p=>p.dataset.country+'|'+p.getAttribute('d')).join(';'))).size,regions:document.querySelectorAll('[data-france-region]').length,removed:document.querySelectorAll('[data-feature="map-size"],[data-feature="map-reference"]').length,groupTitle:document.querySelector('[data-feature="map-cluster"] h3').textContent,reach:document.querySelector('[data-feature="map-reach"] .fc-legend').textContent,france:document.querySelector('[data-feature="map-custom-shapes"] .fc-legend').textContent,oldCaption:document.querySelector('[data-feature="map-shape-conditional"]').innerText.includes('Region performance colors')}));
    assert.deepEqual(map,{count:9,baseCount:7,outlines:1,regions:13,removed:0,groupTitle:'Group nearby nodes into clusters',reach:'Illustrative radius: 500 km',france:'Metropolitan France - 13 regions',oldCaption:false});
    assert.equal(await page.locator('[data-feature="map-lasso"] [data-lasso-area]').count(),1);
   }
   if(file==='shape-map.html'){
    const shape=await page.evaluate(()=>({count:document.querySelectorAll('article').length,outlines:new Set([...document.querySelectorAll('article')].map(e=>[...e.querySelectorAll('[data-country]')].map(p=>p.dataset.country+'|'+p.getAttribute('d')).join(';'))).size,lasso:document.querySelectorAll('[data-lasso-area]').length,removed:document.querySelectorAll('[data-feature="map-custom-shapes"],[data-feature="map-size"],[data-feature="map-reference"]').length,icons:document.querySelectorAll('[data-feature="map-category-icons"] .fc-preview [data-lucide]').length,base64:document.querySelector('[data-feature="map-category-icons"]').textContent.includes('Base64'),builtIn:document.querySelector('[data-feature="map-shapes"] h3').textContent}));
    assert.deepEqual(shape,{count:8,outlines:1,lasso:1,removed:0,icons:3,base64:true,builtIn:'Explore built-in geographic regions'});
   }
   if(file==='waterfall.html'){
    const waterfall=await page.evaluate(()=>({count:document.querySelectorAll('article').length,sequence:document.querySelector('[data-feature="waterfall-sequence"] h3').textContent,arrow:document.querySelectorAll('[data-change-arrow][marker-end]').length,percent:document.querySelector('[data-change-percent]').textContent,marker:document.querySelectorAll('[data-comment-marker]').length,side:document.querySelectorAll('[data-side-comment]').length,stack:document.querySelectorAll('[data-stack-component]').length,main:[...document.querySelectorAll('[data-main-category]')].map(e=>+e.getAttribute('width')),middle:[...document.querySelectorAll('[data-middle-breakdown]')].map(e=>+e.getAttribute('width')),badX:[...document.querySelectorAll('.fc-preview>svg text')].filter(e=>+e.getAttribute('y')>=175&&/^[+−\-]?\d/.test(e.textContent)).map(e=>e.textContent)}));
    assert.deepEqual(waterfall,{count:8,sequence:'Control the column sequence',arrow:1,percent:'+50%',marker:1,side:1,stack:6,main:[44,44],middle:[28,28,28],badX:[]});
   }
   if(file==='timeline.html'){
    const timeline=await page.evaluate(()=>({count:document.querySelectorAll('article').length,dates:document.querySelectorAll('[data-date-tick]').length,monthButtons:document.querySelectorAll('.time-month-hit').length,duplicates:document.querySelectorAll('[data-feature="series-colors"],[data-feature="multiple-series"]').length,refs:document.querySelectorAll('[data-date-reference]').length,markers:document.querySelectorAll('[data-date-reference-marker]').length,markerLines:document.querySelectorAll('[data-feature="lollipop-reference"] .fc-preview line').length,area:document.querySelectorAll('[data-timeline-area]').length,xs:[...document.querySelectorAll('article:first-child [data-date-tick]')].map(e=>+e.getAttribute('x'))}));
    assert.equal(timeline.count,8);assert.equal(timeline.dates,28);assert.equal(timeline.monthButtons,4);assert.equal(timeline.duplicates,0);assert.equal(timeline.refs,4);assert.equal(timeline.markers,4);assert.equal(timeline.markerLines,0);assert.equal(timeline.area,1);assert(Math.abs((timeline.xs[1]-timeline.xs[0])/(timeline.xs[2]-timeline.xs[1])-31/28)<1e-10);
   }
   if(file==='timeseries.html'){
    const timeseries=await page.evaluate(()=>({count:document.querySelectorAll('article').length,dates:document.querySelectorAll('[data-date-tick]').length,monthButtons:document.querySelectorAll('.time-month-hit').length,refs:document.querySelectorAll('[data-date-reference]').length,markers:document.querySelectorAll('[data-date-reference-marker]').length,cluster:document.querySelector('[data-feature="cluster-comparison"] h3').textContent}));
    assert.deepEqual(timeseries,{count:8,dates:28,monthButtons:4,refs:4,markers:4,cluster:'Clustered — compare series'});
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
