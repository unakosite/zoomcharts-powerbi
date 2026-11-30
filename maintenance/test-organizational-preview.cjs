// Repository-only SVG/browser verification, not a Power BI runtime test.
// node maintenance/test-organizational-preview.cjs <playwright-module> <html> <artifact-dir> <chrome-exe>
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require(process.argv[2]);
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.argv[5]});
 const results=[],errors=[];fs.mkdirSync(process.argv[4],{recursive:true});
 try{
  const page=await browser.newPage();page.on('pageerror',e=>errors.push(e.message));
  for(const width of [736,1440])for(const scheme of ['light','dark']){
   await page.setViewportSize({width,height:1000});await page.emulateMedia({colorScheme:scheme,reducedMotion:'reduce'});
   await page.setContent('<style>html{color-scheme:light dark}body{margin:0}</style>'+fs.readFileSync(process.argv[3],'utf8'));
   assert.equal(await page.locator('[data-node-type="card"] rect').count(),3);
   assert.equal(await page.locator('[data-card-role]').count(),3);
   assert.equal(await page.locator('[data-graph-link]').count(),2);
   assert.deepEqual(await page.locator('[data-child-count]').allTextContents(),['2','0','0']);
   assert.equal(await page.locator('[data-donut-legend] [data-legend-member]').count(),3);
   const shares=await page.locator('[data-share]').allTextContents();assert.equal(shares.length,3);
   assert.ok(shares.every(t=>/\d.* · \d.*%/.test(t)&&!/(High|Average|Low)/.test(t)));
   const geometry=await page.evaluate(()=>{
    const box=n=>n.getBoundingClientRect(),reset=document.querySelector('[data-control="reset"]'),outer=box(reset.querySelector('rect')),icon=box(reset.querySelector('[data-reset-icon]')),text=box(reset.querySelector('text'));
    const cards=[...document.querySelectorAll('[data-node-type="card"]')].map(g=>{const r=box(g.querySelector('rect'));return {inside:[...g.querySelectorAll('[data-card-name] text,[data-card-role] text')].every(t=>{const b=box(t);return b.left>=r.left&&b.right<=r.right&&b.top>=r.top&&b.bottom<=r.bottom}),height:r.height,labels:[...g.querySelectorAll('[data-card-name] text,[data-card-role] text')].map(t=>{const b=box(t);return {text:t.textContent,left:b.left-r.left,right:r.right-b.right,top:b.top-r.top,bottom:r.bottom-b.bottom};})};});
    const swatches=[...document.querySelectorAll('[data-donut-legend] circle')].map(n=>({fill:n.getAttribute('fill'),width:box(n).width}));
    return {left:icon.left-outer.left,right:outer.right-text.right,gap:text.left-icon.right,cards,swatches,overflow:document.documentElement.scrollWidth>innerWidth};
   });
   assert.ok(Math.abs(geometry.left-geometry.right)<1.5,JSON.stringify(geometry));assert.ok(geometry.gap>2);
   await page.screenshot({path:path.join(process.argv[4],`organization-${width}-${scheme}.png`),fullPage:true});
   assert.ok(geometry.cards.every(c=>c.inside),'Card labels must fit geometry: '+JSON.stringify(geometry));assert.equal(geometry.overflow,false);
   assert.deepEqual(geometry.swatches.map(s=>s.fill),['#237A57','#A56A12','#B33B3B']);assert.ok(geometry.swatches.every(s=>s.width>3));
   await page.screenshot({path:path.join(process.argv[4],`organization-${width}-${scheme}.png`),fullPage:true});results.push({width,scheme,geometry});
  }
  assert.deepEqual(errors,[]);console.log(JSON.stringify({status:'passed',scope:'Illustrative preview only',results}));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
