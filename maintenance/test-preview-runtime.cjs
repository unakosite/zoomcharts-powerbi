// Repository-only headless regression runner; no real conversation messages.
// node maintenance/test-preview-runtime.cjs <playwright-module> <artifact-directory> [edge-executable]
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require(process.argv[2]||'playwright');
const dir=path.resolve(process.argv[3]),edge=process.argv[4];
(async()=>{
 const browser=await chromium.launch({headless:true,...(edge?{executablePath:edge}:{})});
 const errors=[],results=[];
 try{
  const page=await browser.newPage();page.on('pageerror',e=>errors.push(e.message));
  for(const width of [320,736,1024]){
   await page.setViewportSize({width,height:900});
   for(const theme of ['light','dark']){
    await page.emulateMedia({colorScheme:theme,reducedMotion:'reduce'});
    for(const file of ['options.html','wireframe.html']){
     await page.setContent('<style>html{color-scheme:light dark}body{margin:0}</style>'+fs.readFileSync(path.join(dir,file),'utf8'));
     await page.waitForTimeout(100);
     assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true,`${file} overflow at ${width}`);
     if(file==='options.html'){
      assert.equal(await page.getByRole('button',{name:'Choose this option',exact:true}).count(),5);
      const hierarchy=await page.evaluate(()=>({heading:parseFloat(getComputedStyle(document.querySelector('h2')).fontSize),instruction:parseFloat(getComputedStyle(document.querySelector('.fc-choice')).fontWeight),body:parseFloat(getComputedStyle(document.querySelector('.fc-intro')).fontSize)}));
      assert.ok(hierarchy.heading>hierarchy.body && hierarchy.instruction>=700);
      assert.equal(await page.getByRole('button',{name:/Compare|Shortlist/}).count(),0);
      // Rendering and resizing must never initiate a conversation turn.
      await page.evaluate(()=>{window.sent=[];window.openai={sendFollowUpMessage:async value=>{window.sent.push(value);}};});
      assert.equal(await page.evaluate(()=>window.sent.length),0);
      await page.locator('article[data-feature="map-reach"] button').click();
      const sent=await page.evaluate(()=>window.sent);
      assert.equal(sent.length,1);assert.match(sent[0].prompt,/map-reach/);assert.match(sent[0].prompt,/Which geographic treatment/);
      await page.evaluate(()=>{window.openai.sendFollowUpMessage=async()=>{throw Error('cancelled');};});
      await page.locator('article[data-feature="map-size"] button').click();
      assert.match(await page.locator('.fc-status').innerText(),/not sent/);
      await page.evaluate(()=>{window.openai=undefined;});
      await page.locator('article[data-feature="map-size"] button').click();
      assert.match(await page.locator('.fc-status').innerText(),/unavailable/);
      assert.equal(await page.locator('.fc-actions button:disabled').count(),0);
     }else{
      assert.equal(await page.locator('nav[aria-label="Preview pages"]').count(),0);
      assert.equal(await page.locator('svg [role="button"]').count(),2);
      const reset=await page.locator('[data-control="reset"] rect').boundingBox();
      const nav=await page.locator('[data-page-index="0"] rect').boundingBox();
      assert.ok(Math.abs(reset.y-nav.y)<2,'Reset must share the navigation row');
      assert.ok(await page.locator('[data-reset-icon]').count()===1);
      assert.equal(await page.locator('[data-control="slicer"]').count(),2);
      for(const control of await page.locator('[data-control="slicer"] rect').all()){
       assert.equal(await control.getAttribute('fill'),'none','Slicer surface should integrate with canvas');
      }
      // Page switching preserves reach and area treatments, not just page labels.
      await page.getByRole('button',{name:'Locations & capacity'}).click();
      assert.ok(await page.locator('g[data-kind="map"] path[fill-opacity="0.15"]').count()>0);
      await page.getByRole('button',{name:'Demand & service mix'}).click();
      assert.ok(await page.locator('g[data-kind="time"] polygon').count()>0);
      await page.getByRole('button',{name:'Locations & capacity'}).focus();
      await page.keyboard.press('Enter');
      assert.equal(await page.getByRole('button',{name:'Locations & capacity'}).getAttribute('aria-pressed'),'true');
      await page.getByRole('button',{name:'Demand & service mix'}).click();
      if(width!==320)assert.ok(await page.locator('g[data-kind="table"] text').count()>=6);
     }
     await page.screenshot({path:path.join(dir,`${file}-${width}-${theme}.png`),fullPage:true});
     results.push({file,width,theme,status:'passed'});
    }
   }
  }
  for(const file of ['wireframe-categories.html','wireframe-single.html']){
   if(!fs.existsSync(path.join(dir,file)))continue;
   await page.setViewportSize({width:1024,height:900});
   await page.setContent('<style>html{color-scheme:light dark}body{margin:0}</style>'+fs.readFileSync(path.join(dir,file),'utf8'));
   if(file.includes('categories')){
    await page.getByRole('button',{name:'Locations & capacity'}).click();
    assert.equal(await page.locator('[data-map-legend] text').count(),3);
    assert.equal(await page.locator('[data-map-legend] rect[fill="#0072B2"]').count(),1);
    assert.equal(await page.locator('[data-map-legend] path[fill="#A56600"]').count(),1);
    assert.equal(await page.locator('[data-map-legend] image').count(),1);
   }else assert.equal(await page.locator('[data-page-index]').count(),0);
   await page.screenshot({path:path.join(dir,file+'.png'),fullPage:true});
   results.push({file,width:1024,status:'passed'});
  }
  for(const width of fs.existsSync(path.join(dir,'precision.html'))?[736,1024]:[]){
   await page.setViewportSize({width,height:900});
   await page.setContent('<style>html{color-scheme:light dark}body{margin:0}</style>'+fs.readFileSync(path.join(dir,'precision.html'),'utf8'));
   await page.waitForFunction(()=>document.querySelector('[data-kpi-value]'));
   assert.equal(await page.locator('[data-kpi-value]').textContent(),'4.02');
   assert.deepEqual((await page.locator('[data-share]').evaluateAll(nodes=>nodes.map(n=>n.getAttribute('data-share')))).sort(),['17.7%','32.7%','49.6%']);
   assert.ok((await page.locator('[data-share]').allTextContents()).every(text=>text.includes(' · ')),'Donut slice labels retain values and percentages');
   assert.ok((await page.locator('g[data-kind="bar"]').textContent()).includes('€1,775.2K'));
   const geometry=await page.locator('g[data-kind="kpi"]').evaluate(g=>{const [title,value,context]=g.querySelectorAll('text');const bounds=e=>e.getBoundingClientRect();return {title:bounds(title).bottom,valueTop:bounds(value).top,valueBottom:bounds(value).bottom,context:bounds(context).top,panelBottom:bounds(g.querySelector('rect.plan-panel')).bottom};});
   assert.ok(geometry.title<=geometry.valueTop && geometry.valueBottom<=geometry.context && geometry.context<geometry.panelBottom,'Compact KPI text must not overlap');
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
   await page.screenshot({path:path.join(dir,`precision-${width}.png`),fullPage:true});
   results.push({file:'precision.html',width,status:'passed'});
  }
  assert.deepEqual(errors,[]);console.log(JSON.stringify({cases:results,errors,hostCalls:'mocked; actual conversational delivery untested'},null,2));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

