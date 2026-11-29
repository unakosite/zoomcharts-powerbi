// Repository-only headless checks; no real conversation calls or Power BI access.
// node maintenance/test-relationship-preview.cjs <playwright-module> <artifact-dir> <edge-exe>
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require(process.argv[2]);
const dir=path.resolve(process.argv[3]);
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.argv[4]});
 const errors=[],cases=[];
 try{
  const page=await browser.newPage();page.on('pageerror',error=>errors.push(error.message));
  for(const width of [320,736,1024])for(const theme of ['light','dark']){
   await page.setViewportSize({width,height:900});await page.emulateMedia({colorScheme:theme,reducedMotion:'reduce'});
   await page.setContent('<style>html{color-scheme:light dark}body{margin:0}</style>'+fs.readFileSync(path.join(dir,'graph-options.html'),'utf8'));
   await page.waitForFunction(()=>document.querySelectorAll('article svg').length===5);
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
   assert.equal(await page.locator('article[data-feature="graph-full"] svg circle').count(),6);
   assert.equal(await page.locator('article[data-feature="graph-focus"] svg circle').count(),4);
   const colors=page.locator('article[data-feature="graph-group-colors"]');
   assert.equal(await colors.locator('svg rect').count(),0,'Color default must retain common circle shapes');
   assert.equal(await colors.locator('circle[fill="var(--fc-b)"]').count(),4);
   assert.equal(await page.locator('article[data-feature="graph-group-shapes"] svg rect').count(),2);
   assert.equal(await page.locator('article[data-feature="graph-group-images"] svg image').count(),6);
   assert.match(await page.locator('article[data-feature="graph-group-images"] .fc-needs').innerText(),/images/);
   assert.ok((await page.locator('.fc-report-idea').innerText()).includes('isolated'));
   await page.evaluate(()=>{window.sent=[];window.openai={sendFollowUpMessage:async value=>window.sent.push(value)};});
   assert.equal(await page.evaluate(()=>window.sent.length),0);
   await page.locator('article[data-feature="graph-focus"] button').click();
   assert.equal(await page.evaluate(()=>window.sent.length),1);
   assert.match(await page.evaluate(()=>window.sent[0].prompt),/graph-focus/);
   await page.screenshot({path:path.join(dir,`graph-options-${width}-${theme}.png`),fullPage:true});
   for(const file of ['graph-wireframe.html','donut-labels.html']){
    await page.setContent('<style>html{color-scheme:light dark}body{margin:0}</style>'+fs.readFileSync(path.join(dir,file),'utf8'));
    await page.waitForFunction(()=>document.querySelector('svg g[data-kind]'));
    await page.screenshot({path:path.join(dir,`${file}-${width}-${theme}.png`),fullPage:true});
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
    const gap=await page.locator('[data-control="reset"]').evaluate(group=>{
     const icon=group.querySelector('[data-reset-icon]').getBoundingClientRect();
     const text=[...group.querySelectorAll('text')].find(n=>n.textContent==='Reset Filters').getBoundingClientRect();
     return text.left-icon.right;
    });
    assert.ok(gap>2,`Reset icon needs visible text gap at ${width}px; got ${gap}`);
    if(file==='graph-wireframe.html'){
     assert.equal(await page.locator('[data-graph-node]').count(),5);assert.equal(await page.locator('[data-graph-link]').count(),4);
     assert.equal(await page.locator('[data-graph-node] rect').count(),0);
     assert.ok((await page.locator('g[data-kind="graph"]').textContent()).includes('Site A'));
    }else if(width>500){
     const labels=await page.locator('[data-share]').allTextContents();
     assert.equal(labels.length,3);assert.ok(labels.every(label=>/\d.* · \d.*%/.test(label)),JSON.stringify(labels));
     assert.equal(await page.locator('radialGradient').count(),3);
    }else{
     assert.equal(await page.locator('[data-small-slice-value]').count(),3);
     const size=await page.locator('[data-small-slice-value]').first().evaluate(node=>node.getBoundingClientRect().height);
     assert.ok(size>=9,'Compact preview values need readable text height');
     assert.match(await page.locator('ul').innerText(),/Active: 50 \(50.0%\)/);
    }
   }
   cases.push({width,theme,status:'passed'});
  }
  assert.deepEqual(errors,[]);console.log(JSON.stringify({cases,errors,scope:'Headless preview only; mocked Choose; no live report or runtime validation.'},null,2));
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
