const {chromium}=require('playwright'),path=require('path');
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking']});
 try{
 const p=await b.newPage({viewport:{width:1280,height:800},deviceScaleFactor:1.5,offline:true});
 await p.goto(require('url').pathToFileURL(path.resolve('figures/index.html')).href);
 await p.evaluate(()=>document.fonts.ready);
 for(const el of await p.locator('section').all()){
 const id=await el.getAttribute('id');
 const gap=await el.evaluate(s=>s.lastChild.getBoundingClientRect().top-s.lastChild.previousSibling.getBoundingClientRect().bottom);
 console.log(id,gap);
 await el.screenshot({path:'figures/'+id+'.png'});
 }
 await p.pdf({path:'figures/Project2.pdf',printBackground:true,preferCSSPageSize:true});
 } finally {await b.close()}
})()
