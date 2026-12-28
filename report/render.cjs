const {chromium}=require('playwright'),path=require('path');
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']});
 try{
 const p=await b.newPage({viewport:{width:1280,height:800},deviceScaleFactor:1.5,offline:true});
 await p.goto(require('url').pathToFileURL(path.resolve('report/index.html')).href);
 await p.evaluate(()=>document.fonts.ready);
 for(const el of await p.locator('section').all()){
 const id=await el.getAttribute('id');
 const gap=await el.evaluate(s=>s.lastChild.getBoundingClientRect().top-s.lastChild.previousSibling.getBoundingClientRect().bottom);
 console.log(await el.locator("h1").textContent(),gap);
 }
 await p.pdf({path:'report/第5組_Project2.pdf',printBackground:true,preferCSSPageSize:true});
 } finally {await b.close()}
})()
