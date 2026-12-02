// Compare all approved additional product variants; mocked host only, no report writes.
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const [pw,edge,source,approved]=process.argv.slice(2),{chromium}=require(pw);
const lucide=fs.readFileSync(path.join(path.dirname(pw),'lucide/dist/cjs/lucide.js'),'utf8');
(async()=>{const browser=await chromium.launch({headless:true,executablePath:edge}),errors=[];let comparisons=0;try{
for(const width of [320,736,1024])for(const theme of ['light','dark']){
 const page=await browser.newPage({viewport:{width,height:900},colorScheme:theme});page.on('pageerror',e=>errors.push(String(e)));
 const load=async file=>{await page.setContent(fs.readFileSync(file,'utf8'));await page.addScriptTag({content:'(()=>{var exports={};'+lucide+';window.lucide=exports;lucide.createIcons({icons:lucide.icons});})();'});};
 const capture=async article=>article.evaluate(e=>{e.querySelectorAll('svg[data-lucide]').forEach(icon=>{icon.setAttribute('width','20');icon.setAttribute('height','20')});return {svg:e.querySelector('.fc-preview>svg').innerHTML,legend:e.querySelector('.fc-legend').innerHTML};});
 await load(approved);const expected={};
 for(const article of await page.locator('article').all()){
  const id=await article.getAttribute('data-feature'),select=article.locator('select'),variants=await select.locator('option').evaluateAll(es=>es.map(e=>e.value));
  for(const variant of variants){if(variants.length>1)await select.selectOption(variant);expected[variant+'#'+id]=await capture(article);}
 }
 const products=[...new Set(Object.keys(expected).map(k=>k.split('#')[0].split('|')[0]))];
 for(const product of products){await load(path.join(source,product+'.html'));
  for(const article of await page.locator('article[data-feature^="additional-"]').all()){
   const id=await article.getAttribute('data-feature'),mode=article.locator('[data-selection-mode]'),variants=await mode.count()?['rectangle','lasso']:[''];
   for(const selection of variants){if(selection)await mode.selectOption(selection);const key=product+(selection?'|'+selection:'')+'#'+id;assert.deepEqual(await capture(article),expected[key],JSON.stringify({width,theme,key}));comparisons++;
    const state=await article.evaluate(e=>({proportions:[...e.querySelectorAll('[data-proportion]')].map(e=>+e.dataset.proportion),serrated:e.querySelector('[data-serrated-others]')?.getAttribute('d'),refs:[...e.querySelectorAll('[data-change-reference]')].map(e=>({dash:e.getAttribute('stroke-dasharray'),x1:e.getAttribute('x1'),x2:e.getAttribute('x2'),y1:e.getAttribute('y1'),y2:e.getAttribute('y2')})),arrow:e.querySelector('[data-change-arrow]')?{x1:e.querySelector('[data-change-arrow]').getAttribute('x1'),x2:e.querySelector('[data-change-arrow]').getAttribute('x2'),y1:e.querySelector('[data-change-arrow]').getAttribute('y1'),y2:e.querySelector('[data-change-arrow]').getAttribute('y2')}:null}));
    if(state.proportions.length)for(let i=0;i<12;i+=3)assert.equal(state.proportions.slice(i,i+3).reduce((a,b)=>a+b),100);
    if(state.serrated)assert((state.serrated.match(/L/g)||[]).length>100);
    if(state.arrow){assert.equal(state.refs.length,2);assert(state.refs.every(r=>!r.dash));assert(product==='combo-bar'?state.arrow.y1===state.arrow.y2:state.arrow.x1===state.arrow.x2);}
   }
   if(await mode.count()){await page.setViewportSize({width:width+1,height:900});assert.equal(await mode.inputValue(),'lasso');await page.setViewportSize({width,height:900});}
  }
 }
 await page.close();
}assert.deepEqual(errors,[]);console.log(JSON.stringify({status:'passed',approvedVariantComparisons:comparisons,errors}));
}finally{await browser.close()}})().catch(e=>{console.error(String(e).slice(0,2000));process.exitCode=1});
