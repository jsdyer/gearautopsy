import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const read=p=>readFileSync(new URL('../dist/'+p,import.meta.url),'utf8');
const {devices,reviewed}=JSON.parse(read('catalogue.json'));
const manifest=JSON.parse(readFileSync(new URL('../tool.json',import.meta.url)));
const base='https://coolcode.ca/gearautopsy/';
const sitemap=[...read('sitemap.xml').matchAll(/<loc>(.*?)<\/loc>/g)].map(m=>m[1]);
test('every reviewed device has a canonical page with both sources and a directory entry',()=>{
  const directory=read('browse.html');
  assert.ok(devices.length>=120);
  assert.equal(new Set(sitemap).size,devices.length+2);
  for(const path of ['', 'browse.html', ...manifest.use_cases.map(c=>c.path)])assert.ok(sitemap.includes(base+path));
  for(const d of devices){
    assert.ok(sitemap.includes(base+d.page));
    assert.ok(directory.includes('href="./'+d.page+'"'));
    const page=read(d.page);
    assert.ok(page.includes('rel="canonical" href="'+base+d.page+'"'));
    assert.ok(page.includes('href="./#'+d.id+'"'));
    assert.ok(page.includes('href="'+d.index+'"'));
    assert.ok(d.reviewed<=reviewed);
    assert.ok(d.exhibits.length);
    for(const e of d.exhibits){
      assert.ok(e.available<=d.reviewed);
      assert.ok(e.mirror.startsWith(d.index+'/')&&e.mirror.endsWith('-'+e.id));
      assert.equal(e.official,'https://apps.fcc.gov/eas/GetApplicationAttachment.html?id='+e.id);
      assert.ok(page.includes(e.official)&&page.includes(e.mirror));
    }
  }
});
test('featured IDs exist, older links persist and Pi board and label exhibits stay distinct',()=>{
  const ids=[...read('index.html').matchAll(/class="pick" href="#([^"]+)"/g)].map(m=>m[1]);
  assert.ok(ids.length>=8);
  for(const id of ids)assert.ok(devices.some(d=>d.id===id));
  const pi=devices.find(d=>d.id==='2ABCB-RPI5');
  assert.equal(pi.page,'raspberry-pi-5.html');
  assert.equal(devices.find(d=>d.id==='BKEHAC001').page,'nintendo-switch.html');
  assert.ok(pi.exhibits.some(e=>e.id==='6862345'&&e.kind==='Internal photos'));
  assert.ok(pi.exhibits.some(e=>e.id==='6862346'&&e.kind==='ID label'));
});
