(() => {
  'use strict'
  const $ = (q, scope=document) => scope.querySelector(q)
  const $$ = (q, scope=document) => [...scope.querySelectorAll(q)]
  const en = document.documentElement.lang.startsWith('en')
  const t = (a,b) => en ? a : b
  const production = location.origin === 'https://skatestopper.ca'
  const save = (k,v) => { try {sessionStorage.setItem('ss.'+k,v)} catch {} }
  const read = k => { try {return sessionStorage.getItem('ss.'+k) || ''} catch {return ''} }
  // Remove listeners from the prior language before binding the new header.
  window.ssLanguageListeners?.abort()
  const binding=new AbortController()
  window.ssLanguageListeners=binding
  const nav = $('#nav')
  const trigger = $('.menu-open')
  function menu(open){
    nav.classList.toggle('open',open)
    trigger.setAttribute('aria-expanded',String(open))
  }
  trigger.addEventListener('click', () => {
    const open=!nav.classList.contains('open')
    menu(open)
    if(open) $('summary',nav).focus()
  })
  for(const el of $$('.dropdown')){
    el.addEventListener('toggle', () => {
      if(el.open) for(const other of $$('.dropdown')) if(other!==el) other.open=false
    })
  }
  document.addEventListener('click', e => {
    for(const el of $$('.dropdown')) if(!el.contains(e.target)) el.open=false
    if(!e.target.closest('.top')) menu(false)
  },{signal:binding.signal})
  document.addEventListener('keydown', e => {
    if(e.key!=='Escape')return
    const open=$('.dropdown[open]')
    if(open){open.open=false; $('summary',open).focus()}
    else if(nav.classList.contains('open')) {menu(false);trigger.focus()}
  },{signal:binding.signal})
  const langLink=$('[data-lang]')
  const form=$('#request')
  const service=form?.elements.service
  const material=form?.elements.material
  const city = document.body.dataset.city
  // Only the known public city name, catalogue index and material index persist in this tab.
  if(city) save('city',document.body.dataset.cityName)
  const query=(new URLSearchParams(location.search).get('service')||'').trim().toLowerCase()
  const matched = service && [...service.options].find(o=>o.value && [o.value,o.dataset.other,o.dataset.name.toLowerCase()].includes(query))
  if(matched) save('surface', matched.dataset.key)
  if(document.body.dataset.product)save('surface',document.body.dataset.product)
  if(form) {
    if(!form.elements.city.value) form.elements.city.value=read('city')
    const choice=[...service.options].find(o=>o.dataset.key===read('surface'))
    if(choice) service.value=choice.value
    if(/^[0-4]$/.test(read('material'))) material.value=read('material')
    service.addEventListener('change',()=>save('surface',service.selectedOptions[0].dataset.key||''))
    material.addEventListener('change',()=>save('material',material.value))
  }
  const scenes=$$('.scene')
  const slides=$$('.scene-link')
  let slide=0
  function show(n){
    if(!scenes.length)return
    slide=(n+scenes.length)%scenes.length
    scenes.forEach((el,i)=>{
      el.classList.toggle('active',i===slide)
      el.setAttribute('aria-hidden',String(i!==slide))
      slides[i].hidden=i!==slide
    })
    $('.count span').textContent=String(slide+1).padStart(2,'0')
  }
  if(scenes.length){
    show(0)
    $('.prev').addEventListener('click',()=>show(slide-1))
    $('.next').addEventListener('click',()=>show(slide+1))
  }
  const tiles=$$('.tile')
  function choose(tile,scroll=false){
    const key=tile.dataset.tab
    const panel=$('#'+tile.getAttribute('aria-controls'))
    const opening=panel.hidden
    tiles.forEach(el=>{el.setAttribute('aria-expanded','false'); $('#'+el.getAttribute('aria-controls')).hidden=true})
    if(!opening){save('expand','');return}
    tile.setAttribute('aria-expanded','true')
    panel.hidden=false
    save('surface',key)
    save('expand',location.pathname)
    if(scenes.length && +key<=scenes.length) show(+key-1)
    const select=$('select',panel)
    select.value=read('material')
    if(form){
      service.value=[...service.options].find(o=>o.dataset.key===key).value
      service.dispatchEvent(new Event('input',{bubbles:true}))
    }
    if(scroll) {
      const where=matchMedia('(max-width:740px)').matches ? panel : $('.tiles')
      panel.focus({preventScroll:true})
      where.scrollIntoView({block:'start'})
    }
  }
  for(const tile of tiles){
    tile.addEventListener('click',e=>{
      if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return
      e.preventDefault()
      choose(tile,true)
    })
    if(read('expand')===location.pathname && read('surface')===tile.dataset.tab) choose(tile)
  }
  for(const el of $$('[data-material]')) el.addEventListener('change',()=>{
    save('material',el.value)
    if(form) {material.value=el.value;material.dispatchEvent(new Event('input',{bubbles:true}))}
  })
  const search=$('#filter')
  if(search){
    const normalize=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ')
    function filter(){
      const q=normalize(search.value).trim()
      let count=0
      for(const section of $$('.province')){
        const match=normalize(section.dataset.name).includes(q)
        const cards=$$('.card',section)
        for(const card of cards){
          card.hidden=!match && !normalize(card.textContent).includes(q)
          if(!card.hidden) count++
        }
        section.hidden=!match && !cards.some(c=>!c.hidden)
      }
      $('#result-count').textContent=q ? (count+' '+(count===1?t('city','ville'):t('cities','villes'))):''
    }
    search.addEventListener('input',filter)
    window.addEventListener('pageshow',filter)
  }
  if(!form)return
  const status=$('[role=status]',form), submit=$('[type=submit]',form), edit=$('.edit',form), review=$('.review-box',form)
  const fields=['name','email','phone','city','service','material','message']
  const notice=t('Preview only. Your request will not be sent or saved.','Aperçu seulement. Votre demande ne sera ni envoyée ni enregistrée.')
  let pending=false, requestId='', done=false
  function message(s,ok=false){status.textContent=s;status.classList.toggle('ok',ok)}
  function start(){
    form.classList.remove('reviewing')
    edit.hidden=review.hidden=true
    submit.disabled=false
    $('span',submit).textContent=submit.dataset.review
    message(production?'':notice)
  }
  start()
  edit.addEventListener('click',()=>{start();form.elements.name.focus()})
  form.addEventListener('input', e=>{
    e.target.setCustomValidity?.('')
    requestId=''
    if(!review.hidden && !pending)start()
  })
  // Switch the form language in place if the visitor has typed personal details.
  // The draft stays in JS memory and never enters the URL, logs or web storage.
  langLink.addEventListener('click',async e=>{
    if(done || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey)return
    const dest=new URL(langLink.href)
    const selected=service.selectedOptions[0].dataset.key
    if(selected) save('surface',selected)
    if($('.tile[aria-expanded=true]'))save('expand',dest.pathname)
    if(!fields.some(key=>!['service','material'].includes(key) && form.elements[key].value) && !location.hash){
      if(selected && matched) langLink.href=dest.pathname+'?service='+encodeURIComponent(service.selectedOptions[0].dataset.other)
      return
    }
    if(dest.origin!==location.origin)return
    e.preventDefault()
    if(pending)return
    const draft=Object.fromEntries(fields.map(k=>[k,form.elements[k].value]))
    try {
      const response=await fetch(dest.pathname,{redirect:'error'})
      if(!response.ok)throw Error()
      const doc=new DOMParser().parseFromString(await response.text(),'text/html')
      if(!doc.querySelector('#request')||!doc.querySelector('script[src="/assets/site.js"]'))throw Error()
      const y=scrollY
      const fragment=location.hash==='#surfaces'?'#surfaces':(y<200?'':'#quote')
      history.pushState(null,'',dest.pathname+fragment)
      document.documentElement.lang=doc.documentElement.lang
      document.title=doc.title
      // Preserve the loaded CSS and replace route-specific metadata.
      document.head.querySelectorAll('meta,link[rel="canonical"],link[rel="alternate"],script').forEach(el=>el.remove())
      for(const el of doc.head.querySelectorAll('meta,link[rel="canonical"],link[rel="alternate"],script:not([src])')) document.head.append(el.cloneNode(true))
      document.body.replaceWith(document.importNode(doc.body,true))
      const next=$('#request')
      for(const [key,val] of Object.entries(draft))if(key!=='service')next.elements[key].value=val
      if(selected)next.elements.service.value=$('option[data-key="'+selected+'"]',next).value
      const loader=document.createElement('script')
      loader.src='/assets/site.js'
      loader.onload=()=>{if(fragment==='#surfaces')$('#surfaces').scrollIntoView();else if(y<200)scrollTo(0,0);else $('#quote').scrollIntoView()}
      document.head.append(loader)
    }catch{message(t('Language change failed. Your entries are still here.','Le changement de langue a échoué. Vos réponses sont conservées.'))}
  })
  window.onpopstate=()=>{if(!document.documentElement.lang.startsWith(location.pathname==='/fr'||location.pathname.startsWith('/fr/')?'fr':'en'))location.reload()}
  form.addEventListener('submit', async e=>{
    e.preventDefault()
    if(pending||done)return
    const data=Object.fromEntries(new FormData(form))
    for(const k of fields)data[k]=data[k].trim()
    for(const k of ['name','city','message','phone']){
      const digits=data[k].replace(/\D/g,'')
      const invalid=k==='phone' ? data[k] && (!/^\+?[0-9 ().-]+$/.test(data[k]) || !(data[k][0]==='+'?/^\d{8,15}$/:/^1?\d{10}$/).test(digits)) : data[k].length<(k==='message'?10:1)
      if(invalid){
        form.elements[k].setCustomValidity(k==='phone'? t('Enter a valid phone number.','Entrez un numéro de téléphone valide.') : k==='message'? t('Please enter at least ten characters.','Entrez au moins dix caractères.') : t('Please fill in this field.','Veuillez remplir ce champ.'))
        form.reportValidity();return
      }
    }
    if(review.hidden){
      const list=$('dl',review)
      list.replaceChildren()
      for(const key of fields){
        if(!data[key])continue
        const el=form.elements[key], dt=document.createElement('dt'), dd=document.createElement('dd')
        dt.textContent=el.parentNode.firstChild.textContent.replace('*','')
        dd.textContent=el.selectedOptions?el.selectedOptions[0].textContent:data[key]
        list.append(dt,dd)
      }
      form.classList.add('reviewing')
      edit.hidden=review.hidden=false
      $('span',submit).textContent=production?submit.dataset.submit:t('Test preview','Tester l’aperçu')
      review.tabIndex=-1;review.focus()
      return
    }
    if(!production){message(t('Preview complete. No request was sent or saved.','Aperçu terminé. Aucune demande envoyée ni enregistrée.'),true);return}
    if(data._gotcha){message(t('Please leave the website field empty.','Laissez le champ du site Web vide.'));return}
    data.product=service.selectedOptions[0].textContent
    data.material=data.material ? material.selectedOptions[0].textContent : ''
    data.subject=t('SkateStopper.ca — Quote request','SkateStopper.ca — Demande de soumission')
    pending=submit.disabled=edit.disabled=true
    message(t('Sending…','Envoi en cours…'))
    const controller=new AbortController()
    const timer=setTimeout(()=>controller.abort(),20000)
    try {
      requestId ||= crypto.randomUUID()
      Object.assign(data,{locale:t('en','fr'),page:location.pathname,requestId})
      // Send only after review. An ordinary form POST avoids a CORS preflight.
      const result=await fetch(form.action,{method:'POST',headers:{Accept:'application/json'},
        body:new URLSearchParams(data), credentials:'omit', referrerPolicy:'origin',
        redirect:'error',signal:controller.signal})
      if([400,422].includes(result.status)){
        const body=await result.json().catch(()=>({}))
        start()
        const bad=body.errors?.find?.(issue=>fields.includes(issue.field))
        if(bad){
          const el=form.elements[bad.field]
          el.setCustomValidity(t('Please check this field.','Vérifiez ce champ.'))
          el.reportValidity()
        }
        message(t('Check your details and try again.','Vérifiez les détails et réessayez.'));return
      }
      if(result.status===429){message(t('Too many requests. Please wait or contact us directly.','Trop de demandes. Veuillez patienter ou nous contacter directement.'));return}
      if(!result.ok)throw Error()
      const receipt=await result.json()
      if(receipt.ok===false || receipt.error || receipt.errors?.length)throw Error()
      done=true
      message(t('Thank you. Your quote request has been received.','Merci. Votre demande de soumission a été reçue.'),true)
      review.hidden=edit.hidden=submit.hidden=true
      $('dl',review).replaceChildren()
      form.reset()
      status.tabIndex=-1;status.focus()
    } catch {
      message(t('We could not confirm receipt. Your entries are still here. Try again or contact us directly.','Réception non confirmée. Vos réponses sont conservées. Réessayez ou contactez-nous directement.'))
    } finally{
      clearTimeout(timer)
      pending=submit.disabled=edit.disabled=false
    }
  })
})()
