// Capture review images using the private preview, including lazy-loaded content.
const {chromium}=require('playwright')
const path=require('node:path')
const dir=path.resolve(__dirname,'../previews')
;(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true})
 try {
  for(const [key,url,width,height,full] of [
    ['desktop-en','/',1440,960],['desktop-fr','/fr',1440,960],['phone-en','/',390,844],['phone-fr','/fr',390,844],
    ['homepage','/',1440,960,true],['catalogue','/products',1280,900,true],['city','/fr/montreal',1100,815,true],
    ['quote','/contact?service=skateboard-deterrents-for-ledges',1300,890],['product-mobile','/fr/dissuasifs-skateboard-pour-bancs',390,844,true],
    ['selection','/',1440,820],['guide','/blog/specifying-skate-stoppers-canadian-winter',1350,850,true]
  ]) {
    const p=await b.newPage({viewport:{width,height},reducedMotion:'reduce'})
    await p.goto('http://127.0.0.1:8790'+url)
    if(key==='selection'){
      await p.click('[data-tab="1"]')
      await p.selectOption('#surface-1 select','1')
      await p.evaluate(()=>document.querySelector('#surfaces').scrollIntoView())
    }
    await p.evaluate(async()=>{
      await document.fonts.ready
      await Promise.all([...document.images].filter(i=>!i.closest('[hidden]')).map(i=>{i.loading='eager';return i.decode()}))
    })
    await p.screenshot({path:path.join(dir,key+'.jpg'),quality:89,fullPage:!!full})
    await p.close()
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
