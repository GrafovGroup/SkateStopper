/* Requires the private preview on localhost. Production mode is simulated by
   serving only local disk bytes in a network-intercepted browser context. */
const {chromium}=require('playwright')
const {readFileSync}=require('node:fs')
const {join}=require('node:path')
const assert=require('node:assert/strict')
const preview='http://127.0.0.1:8790'
const messages=[]
async function journey(browser,width,fr){
 const p=await browser.newPage({viewport:{width,height:850},reducedMotion:'reduce'})
 p.setDefaultTimeout(3500)
 const input=key=>p.locator('form [name='+key+']')
 const get=key=>input(key).inputValue()
 const cards=lang=>lang?'/fr':'/'
 const test=(q)=>p.locator(q)
 const requests=[]
 p.on('pageerror',e=>messages.push(e.message))
 p.on('request',r=>{if(r.method()!=='GET'||!r.url().startsWith(preview+'/'))requests.push(r.url())})
 await p.goto(preview+cards(fr))
 if(width<=1020){
  await p.click('.menu-open')
  await p.keyboard.press('Enter')
  assert(await test('nav details[open]').count()===1)
  await p.keyboard.press('Escape')
  await p.keyboard.press('Escape')
  assert(!await test('#nav').isVisible())
 }
 for (const number of [2,3,1]){
  await p.click('.next')
  assert.equal(await p.textContent('.count span'),'0'+number)
  assert.equal(await test('.scene-link:visible').count(),1)
 }
 await p.click('.prev')
 assert.equal(await p.textContent('.count span'),'03')
 await p.click('.pitch .primary')
 await p.click('[data-tab="2"]')
 await p.selectOption('#surface-2 select','2')
 await p.click('#surface-2 .btn')
 assert(p.url().includes(fr?'service=dissuasifs-skateboard-pour-mains-courantes':'service=skateboard-deterrents-for-handrails'))
 assert.equal(await get('material'),'2')
 await p.click('form [type=submit]')
 assert(await test('form :invalid').count()>0)
 await input('name').fill('Preview Person')
 await input('email').fill('person@example.invalid')
 await input('phone').fill('888')
 await input('city').fill('Gatineau')
 await input('message').fill('Example of a round stainless railing')
 await p.click('form [type=submit]')
 assert(await test('input[name=phone]:invalid').count()===1)
 await input('phone').fill('+1 613 555 0144')
 await p.click('[data-lang]')
 const target=fr?'/contact':'/fr/nous-joindre'
 await p.waitForURL(preview+target+'**')
 await p.waitForSelector('form button:enabled')
 assert.equal(await get('name'),'Preview Person')
 assert.equal(await get('service'),fr?'skateboard-deterrents-for-handrails':'dissuasifs-skateboard-pour-mains-courantes')
 assert.equal(await get('material'),'2')
 assert(!p.url().includes('Gatineau'))
 const saved=await p.evaluate(()=>JSON.stringify({...sessionStorage,...localStorage}))
 assert(!/Preview Person|Gatineau|railing|example.invalid/.test(saved))
 await p.click('form [type=submit]')
 assert.match(await p.textContent('.review-box'),/Gatineau/)
 await p.click('form .edit')
 await input('name').fill('Updated Name')
 await p.click('form [type=submit]')
 assert.match(await p.textContent('.review-box'),/Updated Name/)
 await p.click('form [type=submit]')
 assert.match(await p.textContent('[role=status]'),/Aucune|No request/)
 await p.goto(preview+(fr?'/fr/villes':'/cities'))
 await p.fill('#filter','montreal')
 assert.equal(await test('.province .card:visible').count(),1)
 await p.click('.province .card:visible')
 await p.click('.subhero .btn')
 assert.match(await get('city'),/Montr[eé]al/)
 await p.goto(preview+(fr?'/fr/toronto/bloque-skate':'/toronto/skate-stoppers'))
 await p.click('[data-lang]')
 assert.equal(p.url(),preview+(fr?'/toronto/skate-stoppers':'/fr/toronto/bloque-skate'))
 await test('details summary').last().click()
 assert(await test('main details[open] p').isVisible())
 assert.deepEqual(requests,[])
 await p.close()
 console.log('Passed private flow',width,fr?'fr':'en')
}
async function delivery(browser,fr){
 const dir=join(__dirname,'..','dist')
 const context=await browser.newContext({serviceWorkers:'block'})
 const p=await context.newPage()
 p.setDefaultTimeout(4000)
 const origin='https://skatestopper.ca'
 const contact=fr?'/fr/nous-joindre':'/contact'
 const calls=[]
 // Every URL is fulfilled here or aborted. No network pass-through.
 await context.route('**/*',async r=>{
  const req=r.request(),u=new URL(req.url())
  if(u.href==='https://formspree.io/f/mkjbpdej'){
    assert.equal(req.headers().accept,'application/json')
    assert.equal(req.method(),'POST')
    calls.push(req.postDataJSON())
    const code=[503,429,200][calls.length-1]||500
    return r.fulfill({status:code,headers:{'Access-Control-Allow-Origin':origin},json:{ok:code===200}})
  }
  if(u.origin!==origin)return r.abort()
  const file=u.pathname===contact?contact+'.html':u.pathname
  if(!/^(\/assets\/[\w.-]+|\/contact\.html|\/fr\/nous-joindre\.html|\/favicon\.svg|\/manifest\.webmanifest)$/.test(file))return r.abort()
  return r.fulfill({path:join(dir,file)})
 })
 await p.goto(origin+contact)
 for(const [k,v] of Object.entries({name:'Example Person',city:'Ottawa',email:'a@example.invalid',message:'Protect one stone ledge'}))
    await p.fill('[name='+k+']',v)
 await p.selectOption('[name=material]','1')
 await p.selectOption('[name=service]',{index:2})
 await p.click('form [type=submit]')
 assert.equal(calls.length,0)
 for(const msg of [/could not confirm|non confirmée/,/Too many|Trop de/,/received|reçue/]){
  await p.click('form [type=submit]')
  await p.waitForFunction(([pat])=>new RegExp(pat).test(document.querySelector('[role=status]').textContent),[msg.source])
  if(calls.length<3)assert.equal(await p.inputValue('[name=name]'),'Example Person')
 }
 assert.equal(calls.length,3)
 assert.equal(new Set(calls.map(c=>c.requestId)).size,1)
 assert.match(calls[0].material,/Stone|Pierre/)
 assert.equal(calls[0].email,'a@example.invalid')
 assert.equal(calls[0]._gotcha,'')
 assert.equal(calls[0].locale,fr?'fr':'en')
 assert.match(calls[0].product,/Ledges|Rebords/)
 assert.equal(calls[0].page,contact)
 assert.equal(await p.locator('form [type=submit]').isVisible(),false)
 await context.close()
 console.log('Passed intercepted delivery and retries',fr?'fr':'en')
}
;(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true})
 try{
  for(const fr of [false,true]){
   for(const width of [1440,390,720])await journey(b,width,fr)
   await delivery(b,fr)
  }
  assert.deepEqual(messages,[])
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
