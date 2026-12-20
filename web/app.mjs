import {places, selection, sourceLink} from './model.mjs';
const $ = id => document.getElementById(id);
const terms = JSON.parse($('broader').dataset.terms);
const pairs = new Set(JSON.parse($('broader').dataset.pairs));
const keys = ['q','region','facet','group'];
const fields = Object.fromEntries(keys.map(k => [k, $(k === 'q' ? 'query' : k)]));
const status = $('status'), output = $('rows'), take = 20;
const el = (tag,text,cls) => {
  const n = document.createElement(tag);
  if (text !== undefined) n.textContent = text;
  if (cls) n.className = cls;
  return n;
};
function link(label,href) {
  const a = el('a',label); a.href = href; return a;
}
async function read(path) {
  const res = await fetch(new URL(path,import.meta.url));
  if (!res.ok) throw Error(path);
  return res.json();
}
function card(row,cfg) {
  const [name,legal,kind,latin,pop,assessment,date,,area,type] = row;
  const item = el('li');
  item.dataset.status = legal;
  item.append(el('span',legal,'badge'), el('h3',name));
  if (pop && pop !== 'Whole listed entry') item.append(el('strong',pop));
  item.append(el('p',kind+' · '+latin,'edition'));
  const historical = type === 'Historical range of occurrence';
  const range = el('p');
  range.append(el('strong',historical?'Historical range only. ':area?'Reported range. ':'Range unavailable. '),
    area || 'No unique match in the 2025 range tables.');
  item.append(range);
  const term = Object.hasOwn(terms,name) && terms[name];
  if (term && term.length > 2) {
    item.append(link('Compare assessments containing “'+term+'”',
      './results/assessments/?'+new URLSearchParams({q:term})+'#found'));
  }
  if (pairs.has(name)) {
    item.append(link('Compare two '+name+' populations side by side',
      './results/populations/?'+new URLSearchParams({name})));
  }
  if (fields.region.value || fields.group.value || fields.facet.value) {
    const related = new URLSearchParams({q:name});
    item.append(link('Find all listings for '+name,'?'+related+'#matches'));
  }
  const details = el('details');
  details.append(el('summary','Assessment and sources'));
  details.append(el('p','Federal listing · '+legal+'. '+cfg.meanings[legal]));
  details.append(el('p',assessment ? 'Separate scientific assessment · '+assessment+(date?' · '+date:'') :
    'No unique assessment match in the Parks Canada file. The federal listing still applies to this entry.'));
  const sources = el('p','Look for '+latin+' in ');
  for (const [i,label] of [[0,'Schedule 1'],[3,'2025 ranges'],[1,'Parks Canada assessments']]) {
    const url = sourceLink(cfg.sources[i][1]);
    if (url) sources.append(i?' · ':'',link(label,url));
  }
  details.append(sources);
  item.append(details);
  return item;
}

async function main() {
  const [cfg,index] = await Promise.all([read('config.json'),read('data/index.json')]);
  const rows = (await Promise.all(index.groups.map(g => read('data/'+g.file)))).flat()
    .sort((a,b)=>a[0].localeCompare(b[0]) || a[4].localeCompare(b[4]));
  const statuses = Object.keys(cfg.meanings);
  const names = [...new Set(rows.map(r=>r[0]))];
  const regions = [...new Set(rows.flatMap(places))].sort();
  const mapped = rows.filter(r=>places(r).length).length;
  for (const [key,list] of [['group',statuses],['region',regions],['facet',[...new Set(rows.map(r=>r[2]))].sort()]]) {
    for (const v of list) fields[key].add(new Option(v,v));
  }
  let page = 0, found = [];
  function values() {return Object.fromEntries(keys.map(k=>[k,fields[k].value.trim()]));}
  function url(changes={}) {
    const p = new URLSearchParams();
    for (const [k,v] of Object.entries({...values(),...changes})) if (v) p.set(k,v);
    if (page) p.set('page',page+1);
    return location.pathname+(p.size?'?'+p:'')+'#matches';
  }
  const labels={q:'Keyword',facet:'Wildlife group',region:'Assessed range',group:'Federal status'};
  const chips=$('selected');
  function showFilters(filters) {
    const active=keys.filter(k=>filters[k]);
    chips.hidden=!active.length;
    chips.replaceChildren(...active.map(k=>{
      const chip=el('button',filters[k]);
      chip.type='button';
      chip.setAttribute('aria-label','Remove '+labels[k]+': '+filters[k]);
      chip.title='Remove '+labels[k].toLowerCase();
      const remove=el('span','×');
      remove.setAttribute('aria-hidden','true');
      chip.append(remove);
      chip.onclick=()=>{
        fields[k].value='';
        update(true);
        (chips.querySelector('button') || status).focus({preventScroll:true});
      };
      return chip;
    }));
  }
  function draw() {
    const filters = values();
    const result = selection(rows,filters,cfg.aliases);
    found = result.found;
    page = Math.max(0,Math.min(page,Math.ceil(found.length/take)-1));
    $('heading').textContent = Object.values(filters).some(Boolean) ? 'Matching listings' : 'All federal listings';
    const n = found.length, start = page*take;
    $('tally').textContent=n.toLocaleString('en-CA');
    showFilters(filters);
    status.textContent = n ? n+' matching '+(n===1?'entry':'entries')+(n>take?' · Showing '+(start+1)+'–'+Math.min(start+take,n):'') :
      'No matches. Clear a filter or try a shorter name. A missing range can also hide an entry.';
    const key = filters.q.toLowerCase();
    const term = Object.hasOwn(cfg.aliases,key) ? cfg.aliases[key] : filters.q;
    const more = $('broader');
    more.href = './results/assessments/' + (term ? '?'+new URLSearchParams({q:term}) : '');
    more.textContent = /^(extinct|extirpated)$/i.test(term) ? 'See the '+term+' assessments →' :
      (term ? 'Search scientific assessments for “'+term+'”' : 'Compare scientific assessments') +
      ', including Extinct and Not at Risk →';
    if (/^(extinct|extirpated)$/i.test(term)) more.href='./results/'+key+'/';
    const bars = $('statuses');
    bars.replaceChildren();
    if(result.total)bars.append(el('p',filters.group ? 'Select the highlighted status again to see all '+result.total+' entries across statuses.' : 'Select a status to filter these entries.'));
    for (const name of statuses) {
      const n = result.counts.get(name)||0;
      const active=filters.group===name;
      if(!n&&!active)continue;
      const button = el('button');
      button.type='button'; button.dataset.status=name;
      button.setAttribute('aria-pressed',String(active)); button.disabled=!active&&!n;
      button.append(el('strong',name+' · '+n),el('span',cfg.meanings[name]));
      button.onclick=()=>{
        fields.group.value=active?'':name;
        update(true);
        (bars.querySelector('[data-status="'+name+'"]')||status).focus({preventScroll:true});
      };
      bars.append(button);
    }
    $('range-note').textContent=filters.region ?
      'Includes entries whose 2025 assessed range names this region. Missing and historical ranges are excluded. The status is federal.' :
      '';
    $('coverage').textContent='Each separately listed population counts once. The place filter uses broad ranges in the 2025 report. '+mapped+' of '+rows.length+
      ' entries have a matched range. Historical and unmatched entries stay in the nationwide list. A range cannot confirm a local sighting.';
    $('share').href=url();
    output.replaceChildren(...found.slice(start,start+take).map(r=>card(r,cfg)));
    $('prev').disabled=!page; $('next').disabled=start+take>=n;
  }
  function update(push=false,jump=false,keepPage=false) {
    if (!keepPage) page=0;
    draw();
    const next=url();
    history[push?'pushState':'replaceState'](null,'',jump?next:next.split('#')[0]);
    if(jump)$('matches').focus();
  }
  function restore() {
    const p=new URLSearchParams(location.search);
    for(const k of keys) fields[k].value=p.get(k)||'';
    const invalid=keys.filter(k=>p.get(k)&&!fields[k].value);
    for(const k of invalid)fields[k].value='';
    page=/^[1-9]\d*$/.test(p.get('page')) ? Number(p.get('page'))-1 : 0;
    draw();
    if(invalid.length)status.prepend('An unknown filter was cleared. ');
  }
  window.addEventListener('popstate',restore);
  for(const k of keys)fields[k].addEventListener(k==='q'?'input':'change',()=>update());
  $('form').onsubmit=e=>{e.preventDefault();update(true,true);};
  $('clear').onclick=()=>{for(const k of keys)fields[k].value='';update(true);fields.q.focus();};
  $('surprise').disabled=false;
  $('surprise').onclick=()=>{
    const other=names.filter(v=>v!==fields.q.value);
    for(const k of keys)fields[k].value='';
    fields.q.value=other[Math.floor(Math.random()*other.length)]||names[0];
    update(true,true);
  };
  for(const [id,step] of [['prev',-1],['next',1]])$(id).onclick=()=>{
    page+=step;update(true,true,true);status.focus();
  };
  restore();
  if(location.hash==='#matches')$('matches').focus();
}
main().catch(()=>{status.textContent='Could not load the listings. Reload or browse the saved lists below.';});
