const id = name => document.getElementById(name);
const make = (tag, text, css = '') => {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (css) element.className = css;
  return element;
};
const link = (href, title) => {
  const element = make('a', title);
  element.href = href;
  return element;
};
let devices = [];
let results = [];
let selected;
const collapse = value => value.toLowerCase().replace(/[^a-z0-9]/g, '');
const csv = value => {
  const text = String(value || '');
  return '"' + (/^[\t\r\n]|^\s*[=+@-]/.test(text) ? "'" + text : text).replace(/"/g, '""') + '"';
};

function inspect(device, focus = false) {
  selected = device;
  const detail = id('detail');
  if (!device) {

    detail.replaceChildren(make('p', 'No devices match these filters. Try the FCC search for other authorizations.', 'muted'),
      link('https://www.fcc.gov/oet/ea/fccid', 'Official FCC lookup'));
    return;
  }

  detail.replaceChildren(make('p', `FCC ID · ${device.id}`, 'meta'), make('h2', device.name),
    make('p', `${device.maker} · ${device.category}`, 'meta'), make('p', device.summary || 'Match this ID to the label on your device. Accessories and regional models may have separate filings.'));
  const actions=make('div',undefined,'actions');
  actions.append(link('./'+device.page,'Permanent filing page'),link('#query','Search again'),link('#discover','More examples'));
  if(device.alternate)actions.append(link(device.alternate,'More Pi documents on Device.report'));
  detail.append(actions);
  const pairs = make('dl');
  for (const [name, value] of [['Equipment description on filing', device.deviceClass], ['Latest application in reviewed index', device.date], ['Index reviewed',device.reviewed]]) {
    if (value) pairs.append(make('dt', name), make('dd', value));
  }

  const sources = make('p');
  sources.append(link('https://www.fcc.gov/oet/ea/fccid', 'FCC lookup instructions'), ' · ', link(device.index, 'Full exhibit index (independent)'));
  if(device.modelGuide)sources.append(' · ',link(device.modelGuide,'Check Kobo models'));
  const peers=devices.filter(d=>d.category===device.category && d!==device)
    .sort((a,b)=>Number(b.name.split(' ')[0]===device.name.split(' ')[0])-Number(a.name.split(' ')[0]===device.name.split(' ')[0]) || Math.abs(Date.parse(a.date)-Date.parse(device.date))-Math.abs(Date.parse(b.date)-Date.parse(device.date)));
  detail.append(make('p','Open an exhibit on the independent FCC ID site or request the original from the FCC. If one site is unavailable, try the other.','hint'));
  const chosen = id('type').value;
  const files = device.exhibits.filter(exhibit => !chosen || exhibit.kind === chosen);
  if (!files.length) detail.append(make('p', 'No matching public files in this selection.', 'notice'));
  for (const kind of new Set(files.map(exhibit => exhibit.kind))) {
    const section = make('section', undefined, 'data-block');
    const items = make('ul');
    for (const exhibit of files.filter(exhibit => exhibit.kind === kind)) {
      const row = make('li');
      const date = exhibit.available ? ` · ${exhibit.available}` : '';
      const title = make('p', exhibit.title);
      const paths = make('p');
      paths.append(make('span', `Exhibit ${exhibit.id}${date} · `, 'meta'),
        link(exhibit.mirror, 'View on FCC ID'), ' · ', link(exhibit.official, 'FCC original'));
      row.append(title, paths);
      items.append(row);
    }
    section.append(make('h3', kind), items);
    detail.append(section);
  }
  detail.append(make('h3','Check the filing'),pairs,sources);
  if(peers.length){
    const related=make('div',undefined,'chips');
    related.id='similar';
    related.tabIndex=-1;
    actions.append(link('#similar','Related devices ↓'));
    for(const other of peers.slice(0,5)){
      const a=link('#'+other.id,other.name);a.className='chip';related.append(a);
    }
    detail.append(make('h3','Try another device in '+device.category.toLowerCase()),related);
  }
  if (focus) reveal(detail);
}

function render() {
  const container = id('results');
  container.replaceChildren();
  for (const device of results) {
    const button = make('button', device.name, 'result');
    button.type = 'button';
    button.setAttribute('aria-current', String(device === selected));
    button.append(make('span', `${device.id} · ${device.category}`));
    button.addEventListener('click', () => {
      history.pushState(null,'','#'+device.id);
      inspect(device,true);
      for (const item of container.querySelectorAll('button')) item.setAttribute('aria-current', String(item === button));
    });
    const row = make('li');
    row.append(button);
    container.append(row);
  }
  const category=id('category').value;
  id('message').textContent = (category?category+' · ':'')+results.length+' of '+devices.length+' curated devices. Select a model for its exhibits.';
  if(selected){
    const jump=link('#detail','Open '+selected.name+' ↓');
    id('message').append(' ',jump);
  }
  id('count').textContent = results.length;
  id('export').disabled = !results.length;
}

function filter(preferred = selected) {
  const query = id('query').value.trim().replace(/^FCC\s+ID\s*[:#]?\s*/i, '');
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  const category = id('category').value;
  const type = id('type').value;
  results = devices.filter(device => (!category || device.category === category)
    && (!type || device.exhibits.some(exhibit => exhibit.kind === type))
    && (!words.length || words.every(word => device.search.includes(word) || (collapse(word) && device.compact.includes(collapse(word)))) || (collapse(query) && device.compact.includes(collapse(query)))));
  inspect(results.includes(preferred) ? preferred : results[0]);
  render();
}

const clearHash=()=>history.replaceState(null,'',location.pathname+location.search);
for (const field of ['query','category','type']) id(field).addEventListener('input', () => {clearHash();filter();});
id('reset').addEventListener('click', () => {
  clearHash();
  for (const field of ['query','category','type']) id(field).value = '';
  filter();
  id('query').focus();
});
id('export').addEventListener('click', () => {
  const type = id('type').value;
  const rows = [['fcc_id','device','manufacturer','kind','document_id','available','fcc_original','independent_reference']];
  for (const device of results) {
    for (const exhibit of device.exhibits.filter(file => !type || file.kind === type)) {
      rows.push([device.id, device.name, device.maker, exhibit.kind, exhibit.id, exhibit.available, exhibit.official, exhibit.mirror]);
    }
  }
  const url = URL.createObjectURL(new Blob([rows.map(row => row.map(csv).join(',')).join('\r\n')], {type:'text/csv;charset=utf-8'}));
  const download = link(url, '');
  download.download = 'gear-autopsy-exhibits.csv';
  download.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
try {
  const response = await fetch('./catalogue.json');
  if (!response.ok) throw Error('Catalogue not available');
  const source = await response.json();
  devices = source.devices.map(device => ({
    ...device,
    search: [device.id, device.name, device.category, device.maker, device.summary, device.deviceClass, ...device.exhibits.flatMap(e=>[e.title,e.kind,e.id])]
      .join(' ').toLowerCase(),
    compact:collapse([device.id,device.name,device.maker].join(' '))
  }));
  for (const category of [...new Set(devices.map(device => device.category))].sort()) {
    id('category').append(new Option(category, category));
  }
  id('controls').disabled = false;
  id('surprise').disabled=false;
  id('surprise').onclick=()=>{
    const pool=devices.filter(d=>d!==selected);
    location.hash=pool[Math.floor(Math.random()*pool.length)].id;
  };
  window.addEventListener('hashchange',()=>route(false));
  document.addEventListener('click',event=>{
    const a=event.target.closest('a[href^="#"]');
    if(a && a.hash===location.hash && !event.metaKey && !event.ctrlKey && !event.shiftKey)route(false);
  });
  route(true);
} catch {
  id('message').textContent = 'The catalogue could not be loaded. Reload or open the official FCC source below.';
}

function reveal(node){
  node.focus({preventScroll:true});
  node.scrollIntoView({block:'start'});
}
function route(initial){
  let fragment;
  try{fragment=decodeURIComponent(location.hash.slice(1));}catch{fragment='';}
  const device=devices.find(d=>collapse(d.id)===collapse(fragment));
  const category=fragment.startsWith('category=')?fragment.slice(9):'';
  if(!initial && fragment && !category && !device && document.getElementById(fragment))return;
  for(const field of ['query','category','type'])id(field).value='';
  if(category)id('category').value=category;
  filter(device || (category?null:devices.find(d=>d.id==='2ABCB-RPI5')));
  const current=id('results').querySelector('[aria-current=true]');
  if(current)id('results').scrollTop=current.offsetTop-id('results').offsetTop;
  if(device)reveal(id('detail'));
  else if(category && id('category').value)reveal(id('message'));
  else if(fragment && document.getElementById(fragment))reveal(document.getElementById(fragment));
  else if(fragment){
    id('query').value=fragment;
    filter();
    reveal(id('message'));
  }
}
