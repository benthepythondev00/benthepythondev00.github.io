'use strict'
const {view,session,attribution,qa} = document.body.dataset
const plans = JSON.parse(document.querySelector('#terms').textContent)
const read = k => { try { return localStorage.getItem(k) } catch { return null } }
const save = (k,v) => { try { localStorage.setItem(k,v) } catch {} }
const context = {sid:session,...JSON.parse(attribution)}
window.dataLayer = window.dataLayer || []
function emit(event) {
  window.dataLayer.push({event,session_id:session})
  fetch('/event',{method:'POST',keepalive:true,headers:{'Content-Type':'application/json','X-IE-Session':session},
    body:JSON.stringify({...context,event,consent:read('analytics')!=='decline'})}).catch(()=>{})
}
function attribute(link) {
  const url = new URL(link.href)
  for(const [key,value] of Object.entries(context)) url.searchParams.set(key,value)
  link.href = url.href
}
// Only carry campaign parameters on first-party acquisition paths.
if(Object.keys(context).length > 1){
  for(const link of document.querySelectorAll('a[href^="/"]')){
    const target = new URL(link.href)
    if(target.origin === location.origin && ['/', '/sample', '/method', '/lookup'].includes(target.pathname)) attribute(link)
  }
  for(const form of document.querySelectorAll('#lookup')){
    for(const [name,value] of Object.entries(context)){
      const input = document.createElement('input')
      Object.assign(input,{type:'hidden',name,value})
      form.append(input)
    }
  }
}
const purchase = document.querySelector('#purchase')
if(purchase){
  for(const [name,value] of Object.entries(context)){
    const input = document.createElement('input')
    Object.assign(input,{type:'hidden',name,value})
    purchase.append(input)
  }
  purchase.addEventListener('submit',()=>emit('signup'))
}
for (const el of document.querySelectorAll('a[data-buy]')){
  attribute(el)
  el.addEventListener('click',()=>{pricing();emit('checkout_start')})
}
for(const form of document.querySelectorAll('#lookup')){
  form.addEventListener('submit',()=>emit('lookup'))
}
for(const el of document.querySelectorAll('[download]')){
  el.addEventListener('click',()=>emit('sample_download'))
}
let seen = false
function pricing(){
  if(!seen){ emit('pricing_view'); seen = true }
}
if(view==='home'){
  emit('landing')
  const observer = new IntersectionObserver(entries=>{
    if(entries.some(entry=>entry.isIntersecting)){pricing();observer.disconnect()}
  })
  observer.observe(document.querySelector('#pricing'))
  const buttons = document.querySelectorAll('[data-period]')
  for(const button of buttons)button.addEventListener('click',()=>{
    for(const other of buttons)other.setAttribute('aria-pressed',String(button===other))
    for(const link of document.querySelectorAll('[data-tier]')){
      const key = link.dataset.tier, plan = plans[key+button.dataset.period]
      document.querySelector('[data-price="'+key+'"]').textContent =
        '$'+plan.amount.toLocaleString('en-US')+'/'+plan.interval
      link.href = '/checkout?plan='+plan.code
      attribute(link)
    }
  })
}
const updates = document.querySelector('#updates')
if(updates){
  const observer = new MutationObserver(()=>{
    if(updates.querySelector('.ie-cap-ok')){emit('lead');observer.disconnect()}
  })
  observer.observe(updates,{subtree:true,attributes:true,childList:true})
}
if(view==='privacy'){
  for(const id of ['analytics','decline'])document.getElementById(id).addEventListener('click',()=>{
    save('analytics',id)
    document.getElementById('choice').textContent = id==='analytics'?'Analytics allowed.':'Analytics declined.'
    if(id==='analytics') loadTags()
  })
}
function loadTags(){
  if(qa==='yes'||document.querySelector('#gtm'))return
  window.dataLayer.push({'gtm.start':Date.now(),event:'gtm.js'})
  const tag=document.createElement('script')
  tag.id='gtm';tag.async=true;tag.src='https://www.googletagmanager.com/gtm.js?id=GTM-PQG7BMFT'
  document.head.append(tag)
}
if(read('analytics')==='analytics' && ['home','sample','method','checkout'].includes(view))loadTags()
