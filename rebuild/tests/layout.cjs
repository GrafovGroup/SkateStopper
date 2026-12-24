#!/usr/bin/env node
/**
 * Run from any directory with Playwright and Chrome installed.
 * node rebuild/tests/layout.cjs [--quick] [--workers=6] [--dist=/path/to/public]
 * This test owns a fresh loopback server on 8792. It never follows production links.
 */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const {chromium} = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const args = process.argv.slice(2);
const option = key => args.find(x => x.startsWith('--' + key + '='))?.split('=').slice(1).join('=');
const DIST = path.resolve(option('dist') || path.join(ROOT,'dist'));
const WORKERS = Number(option('workers') || 6);
if (!Number.isInteger(WORKERS) || WORKERS < 1 || WORKERS > 16) throw Error('Use 1 to 16 workers.');
const QUICK = args.includes('--quick');
const BASE = 'http://127.0.0.1:8792';
const routes = fs.readdirSync(DIST,{recursive:true}).filter(s => s.endsWith('.html'))
  .map(s => s === 'index.html' ? '/' : '/' + s.slice(0,-5).split(path.sep).join('/')).sort();
const paths = new Set(routes);
const important = [
  '/', '/fr', '/contact', '/fr/nous-joindre', '/products', '/fr/produits',
  '/industries', '/fr/secteurs', '/cities', '/fr/villes', '/about', '/fr/a-propos',
  '/blog', '/fr/blogue', '/faq', '/fr/faq', '/privacy', '/fr/confidentialite',
  '/terms', '/fr/conditions', '/toronto', '/fr/toronto', '/british-columbia', '/fr/colombie-britannique',
  '/toronto/skate-stoppers', '/fr/toronto/bloque-skate', '/fr/montreal/dissuasifs-skateboard-pour-mains-courantes',
  '/calgary/commercial-real-estate', '/fr/montreal/immobilier-commercial', '/404', '/fr/404',
  ...routes.filter(s => /^\/(?:fr\/)?(?:blog|blogue)\//.test(s)),
  ...routes.filter(s => /^\/(?:fr\/)?(?:skate|dissuasif|bloque-|anti-skate|no-skate|government|gouvernement|transit-|autorites-|municipal|schools-|ecoles-|condominiums-|coproprietes|retail-|commerces-|commercial-|immobilier-)/.test(s) && !s.replace(/^\/(?:fr\/)?/, '').includes('/')),
];
const sample = [...new Set(important)].filter(s => paths.has(s));
const source = fs.readFileSync(path.join(ROOT,'..','docs','pages.csv'),'utf8')
  .split(/\r?\n/).slice(1).filter(Boolean).map(row => row.split(',')[0]);
const missing = [...source, '/404','/fr/404'].filter(s => !paths.has(s));
if (!source.length || missing.length) throw Error('Missing archived paths ' + missing.slice(0,8).join(', '));

const start = Date.now();
const errors = new Map();
const totals = {pages:0, links:0, images:0, requests:0, external:0, scripts:0, failures:0, menus:0};
function issue(type, route, detail='') {
  const key = type + (detail ? ' · ' + String(detail).replaceAll(BASE,'').slice(0,180) : '');
  const hit = errors.get(key) || {count:0,examples:[]};
  if (hit.examples.length < 4) hit.examples.push(route);
  hit.count++;
  errors.set(key,hit);
  if (++totals.failures <= 5) console.error(route, key);
}

function startServer() {
  const child = spawn('python3',['-B',path.join(ROOT,'hosting','preview.py'),DIST,'--port','8792'],
                      {stdio:['ignore','pipe','inherit']});
  const stop = () => { if (child.exitCode === null && child.signalCode === null) child.kill('SIGTERM'); };
  process.on('exit',stop);
  for (const signal of ['SIGINT','SIGTERM']) {
    process.once(signal,() => { stop(); process.exit(130); });
  }
  return {child, stop, ready: new Promise((resolve,reject) => {
    const timer = setTimeout(() => reject(Error('Timed out waiting for port 8792')),15000);
    child.once('error', e => {clearTimeout(timer); reject(e);});
    child.once('exit', () => {clearTimeout(timer); reject(Error('Preview exited. Check port 8792 is free.'));});
    child.stdout.on('data', b => {
      if (b.toString().includes(BASE)) {clearTimeout(timer); resolve();}
    });
  })};
}

// Execute inside the page, returning small records to the coordinator.
async function inspect({route, width, isError}) {
  const issues = [];
  const fail = (test, detail) => issues.push([test,detail]);
  const all = sel => [...document.querySelectorAll(sel)];
  const language = /^\/fr(?:\/|$)/.test(route) ? 'fr' : 'en';
  const other = language === 'fr' ? 'en' : 'fr';
  const visible = node => node?.getBoundingClientRect().width > 0;
  const images = [...document.images];
  images.forEach(i => { i.loading = 'eager'; });
  const decode = async i => {
    try { await i.decode(); }
    catch (_) { fail('Image decode', i.currentSrc || i.src); }
    if (!i.complete || !i.naturalWidth || !i.naturalHeight) fail('Broken image', i.currentSrc || i.src);
    if (!i.hasAttribute('alt')) fail('Missing alt attribute', i.src);
  };
  await Promise.all([document.fonts.ready, ...images.map(decode)]);
  for (const face of document.fonts) if (face.status === 'error') fail('Font failed',face.family);
  if (!all('link[rel="stylesheet"]').every(node => node.sheet) || !document.styleSheets.length)
    fail('Stylesheet failed');
  if (!document.title.trim()) fail('Empty title');
  if (document.documentElement.lang !== language + '-CA') fail('Page language',document.documentElement.lang);
  if (all('h1').length !== 1 || !visible(document.querySelector('main h1'))
      || !document.querySelector('main h1')?.textContent.trim()) fail('Expected one visible main H1');
  if (all('main').length !== 1 || !document.querySelector('footer')) fail('Missing landmarks');
  if (!visible(document.querySelector('header a.wordmark')) || !visible(document.querySelector('header a[data-quote]')))
    fail('Hidden header action');
  const lng = document.querySelector('header a[data-lang]');
  if (!visible(lng) || lng.lang !== other || (lng.pathname.startsWith('/fr/') || lng.pathname === '/fr') !== (other === 'fr'))
    fail('Language switch unavailable');
  if (!isError) {
    const alternate = document.querySelector('link[hreflang="' + other + '-CA"]');
    if (!alternate || new URL(alternate.href).pathname !== lng?.pathname) fail('Translation link differs from alternate');
  }
  const menu = document.getElementById('nav');
  const trigger = document.querySelector('.menu-open');
  if (visible(menu) === visible(trigger) || !menu?.querySelector('a')) fail('Header navigation unavailable');
  const ids = all('[id]').map(n => n.id);
  if (new Set(ids).size !== ids.length) fail('Duplicate ID');
  for (const el of all('[aria-controls]')) if (!document.getElementById(el.getAttribute('aria-controls')))
    fail('Missing aria-controls target',el.getAttribute('aria-controls'));
  const links = [];
  for (const a of all('a')) {
    if (!a.getAttribute('href')?.trim()) { fail('Empty anchor'); continue; }
    if (/^(?:tel|mailto):/.test(a.protocol)) continue;
    if (a.origin !== location.origin) { fail('Nonlocal site link',a.href); continue; }
    links.push(a.pathname);
    if (a.hash && a.pathname === route && !document.getElementById(decodeURIComponent(a.hash.slice(1))))
      fail('Missing fragment',a.hash);
  }
  const root = document.documentElement;
  if (window.innerWidth !== width) fail('Viewport width',window.innerWidth);
  if (root.scrollWidth > root.clientWidth + 1) {
    const overflow = all('body *').find(el => el.getBoundingClientRect().right > root.clientWidth + 1);
    fail('Horizontal overflow', (overflow?.tagName || 'page') + '.' + (overflow?.getAttribute('class') || '') +
         ' by ' + (root.scrollWidth - root.clientWidth) + 'px');
  }
  for (const el of all('h1, h2, h3, .btn, summary, .wordmark, header a.language')) {
    if (!visible(el)) continue;
    const box = el.getBoundingClientRect();
    if (box.left < -2 || box.right > width + 2)
      fail('Outside viewport',el.tagName + '.' + el.className);
    if (el.clientWidth && el.scrollWidth > el.clientWidth + 3 && el.matches('h1,h2,h3'))
      fail('Heading exceeds container', el.tagName + ' ' + el.textContent.trim().slice(0,48));
  }
  return {issues, links, images:images.length};
}

async function menuCheck(page,width,tag) {
  if (width <= 1020) await page.locator('.menu-open').click({timeout:1500});
  const menu = page.locator('#nav');
  if (!await menu.isVisible()) throw Error('Menu did not open');
  const summary = menu.locator('details > summary').first();
  await summary.click({timeout:1500});
  const destination = menu.locator('details[open] a').first();
  const box = await destination.boundingBox({timeout:1500});
  if (!box || box.x < -1 || box.x + box.width > width + 1)
    issue('Expanded menu item outside viewport',tag);
  if (width <= 1020) {
    await page.locator('.menu-open').click({timeout:1500});
    if (await menu.isVisible()) issue('Menu did not close',tag);
  }
  totals.menus++;
}

async function checkSize(browser,width,height,list) {
  const context = await browser.newContext({
    viewport:{width,height}, isMobile:width <= 768, hasTouch:width <= 768,
    reducedMotion:'reduce', serviceWorkers:'block', deviceScaleFactor:1
  });
  await context.route(/^(?!http:\/\/127\.0\.0\.1:8792\/)/, async route => {
    totals.external++;
    issue('External network request',width + 'px',route.request().url());
    await route.abort('blockedbyclient');
  });
  let index=0, done=0;
  async function worker() {
    const page = await context.newPage();
    let tag = '', expectedError = false;
    page.on('pageerror',e => issue('Page exception',tag,e.message));
    page.on('console',msg => {
      if (msg.type() !== 'error') return;
      if (expectedError && /Failed to load resource.*404/.test(msg.text())) return;
      issue('Console error',tag,msg.text());
    });
    page.on('request',req => {
      totals.requests++;
      if (req.resourceType() === 'script') totals.scripts++;
      if (req.method() !== 'GET') issue('Unexpected request method',tag,req.method());
    });
    page.on('requestfailed',req => issue('Request failed',tag,req.url()+' '+req.failure()?.errorText));
    page.on('response',res => {
      if (res.status() >= 400 && !(res.request().isNavigationRequest() && expectedError && res.status() === 404))
        issue('HTTP ' + res.status(),tag,res.url());
    });
    while (index < list.length) {
      const current = list[index++];
      expectedError = current === '/404' || current === '/fr/404';
      tag = width + ' ' + current;
      try {
        const response = await page.goto(BASE + current,{waitUntil:'load',timeout:15000});
        if (response.status() !== (expectedError ? 404 : 200) || page.url() !== BASE+current)
          issue('Unexpected navigation',tag,response.status() + ' ' + page.url());
        if (!response.headers()['x-robots-tag']?.includes('noindex')) issue('Missing preview noindex',tag);
        const result = await page.evaluate(inspect, {route:current, width, isError:expectedError});
        for (const [name,detail] of result.issues) issue(name,tag,detail);
        for (const target of result.links) if (!paths.has(target)) issue('Unresolved page link',tag,target);
        totals.links += result.links.length;
        totals.images += result.images;
        if (current === '/' || current === '/fr') await menuCheck(page,width,tag);
      } catch (e) {issue('Page check interrupted',tag,e.message);}
      ++totals.pages;
      if (++done % 500 === 0 || done === list.length) {
        console.log(width + 'px ' + done + '/' + list.length + ' · ' +
                    Math.round((Date.now()-start)/1000) + 's · ' + totals.failures + ' findings');
      }
    }
  }
  try { await Promise.all(Array.from({length:WORKERS},worker)); }
  finally { await context.close(); }
}

async function run() {
  const server = startServer();
  let browser;
  try {
    await server.ready;
    browser = await chromium.launch({channel:'chrome',headless:true,
      args:['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--disable-background-networking']});
    console.log('Chrome ' + browser.version() + ' · ' + paths.size + ' HTML files · ' +
               sample.length + ' representative routes · ' + WORKERS + ' workers');
    for (const [width,height] of [[320,740],[768,1024],[1440,1000],[390,844]]) {
      await checkSize(browser,width,height,QUICK || width === 320 || width === 768 ? sample : routes);
    }
  } finally {
    if (browser) await browser.close();
    const done = server.child.exitCode === null && !server.child.signalCode ? once(server.child,'exit') : null;
    server.stop();
    if (done) await done;
  }
  console.log(JSON.stringify(totals));
  if (errors.size) {
    for (const [name,summary] of [...errors.entries()].sort((a,b) => b[1].count - a[1].count).slice(0,40))
      console.error(summary.count + ' × ' + name + ' · ' + summary.examples.join(', '));
    process.exitCode = 1;
  }
}

run().catch(e => {console.error(e); process.exitCode = 1;});
