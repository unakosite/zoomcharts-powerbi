// Synthetic local browser checks. No report access or real host-message submission.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const [playwright,edge,directory,approved,product='timeline']=process.argv.slice(2),dir=path.resolve(directory);
const {chromium}=require(playwright);
(async()=>{const browser=await chromium.launch({executablePath:edge,headless:true});try{
 const errors=[],page=await browser.newPage({viewport:{width:736,height:900}});page.on('pageerror',e=>errors.push(String(e)));
 async function load(file){await page.setContent(fs.readFileSync(file,'utf8'));await page.evaluate(()=>document.fonts.ready);}
 async function snapshot(file){await load(file);return await page.locator('article').evaluateAll(nodes=>nodes.map(n=>({chart:n.querySelector('.fc-preview').innerHTML,legend:n.querySelector('.fc-legend').innerHTML,hidden:n.querySelector('.fc-legend').hidden})));}
 if(approved)assert.deepEqual(await snapshot(path.join(dir,product+'.html')),await snapshot(path.resolve(approved)),'approved Timeline parity');
 for(const file of fs.readdirSync(dir).filter(f=>f.startsWith('before-')&&f.endsWith('.html')))assert.deepEqual(await snapshot(path.join(dir,file)),await snapshot(path.join(dir,file.slice(7))),file+' unchanged');
 await load(path.join(dir,'context-'+product+'.html'));
 const context=await page.evaluate(()=>{const f=document.querySelector('[data-feature="reference-series"]');return {labels:[...f.querySelectorAll('[data-date-tick]')].map(e=>e.textContent),heights:[...f.querySelectorAll('rect')].map(e=>+e.getAttribute('height')),refs:[...f.querySelectorAll('[data-date-reference]')].map(e=>+e.getAttribute('y1')),area:document.querySelectorAll('[data-timeline-area]').length,legend:document.querySelector('[data-feature="mixed-series"] .fc-legend').textContent};});
 assert.deepEqual(context.labels,['01 Jan','01 Feb','01 Mar']);assert.deepEqual(context.heights,[25,50,100]);[152-40/120*100,152-55/120*100,152-100/120*100].forEach((v,i)=>assert(Math.abs(context.refs[i]-v)<1e-8));assert.equal(context.area,0);assert.match(context.legend,/Actual tickets/);assert.match(context.legend,/Planned tickets/);assert.match(context.legend,/Shared scale: tickets/);
 await page.close();
 for(const width of [320,736,1024])for(const theme of ['light','dark']){
  const p=await browser.newPage({viewport:{width,height:900},colorScheme:theme});p.on('pageerror',e=>errors.push(String(e)));await p.setContent(fs.readFileSync(fs.existsSync(path.join(dir,'interaction-planning-'+product+'.html'))?path.join(dir,'interaction-planning-'+product+'.html'):path.join(dir,'interaction-planning.html'),'utf8'));await p.evaluate(t=>{document.documentElement.style.colorScheme=t;return document.fonts.ready},theme);
  const card=p.locator('[data-feature="time-navigation"]');assert.equal(await p.locator('article').count(),1);
  for(const [month,days,total] of [['Jan',31,60],['Apr',30,105]]){
   await card.getByRole('button',{name:'Drill into '+month+' 2025 days',exact:true}).click();assert.equal(await card.locator('[data-explore-column]').count(),days);const sum=await card.locator('.fc-preview').evaluate(b=>b._timeExplore.visibleValues.reduce((a,b)=>a+b,0));assert(Math.abs(sum-total)<1e-9);await card.getByRole('button',{name:'← Months',exact:true}).click();
  }
  const feb=card.getByRole('button',{name:'Drill into Feb 2025 days',exact:true});await feb.focus();await p.keyboard.press('Enter');assert.equal(await card.locator('[data-explore-column]').count(),28);assert(Math.abs(await card.locator('.fc-preview').evaluate(b=>b._timeExplore.visibleValues.reduce((a,b)=>a+b,0))-90)<1e-9);
  await card.locator('.fc-preview').scrollIntoViewIfNeeded();const box=await card.locator('.fc-preview').boundingBox(),point=(x,y)=>({x:box.x+x/360*box.width,y:box.y+y/250*box.height}),a=point(52+6/27*256,181),b=point(52+20/27*256,181);
  await p.mouse.move(a.x,a.y);await p.mouse.down();await p.mouse.move(b.x,b.y,{steps:10});await p.mouse.up();assert.equal(await card.locator('[data-selected-period]').textContent(),'07 Feb – 21 Feb');
  await p.setViewportSize({width:width+1,height:900});assert.equal(await card.locator('[data-selected-period]').textContent(),'07 Feb – 21 Feb');assert.equal(await card.locator('[data-explore-column]').count(),28);
  await card.getByLabel('Period start',{exact:true}).fill('2025-02-05');await card.getByLabel('Period end',{exact:true}).fill('2025-02-12');assert.equal(await card.locator('[data-selected-period]').textContent(),'05 Feb – 12 Feb');
  await card.getByRole('button',{name:'← Months',exact:true}).click();assert.equal(await card.locator('[data-explore-column]').count(),4);await p.close();
 }
 assert.deepEqual(errors,[]);console.log(JSON.stringify({passed:true,interactionViews:6,checks:['approved parity','other products unchanged','date/reference alignment','month/day totals','pointer selection','keyboard controls','resize persistence']}));
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
