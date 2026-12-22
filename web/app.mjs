import {places, selection, sourceLink, listingsCsv} from './model.mjs?v=flora2';
const $ = id => document.getElementById(id);
const terms = JSON.parse($('broader').dataset.terms);
const pairs = new Set(JSON.parse($('broader').dataset.pairs));
const keys = ['q','region','other','facet','group'];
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
  const range = el('p','', 'reported');
  range.append(el('strong',historical?'Historical range only. ':area?'Reported range. ':'Range unavailable. '),
    area ? '' : 'No unique match in the 2025 range tables.');
  if (area) {
    const selected = [fields.region.value,fields.other.value];
    area.split(', ').forEach((place,i)=>{
      if (i) range.append(', ');
      range.append(!historical && selected.includes(place) ? el('mark',place) : place);
    });
  }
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
  const [cfg,index] = await Promise.all([read('config.json?v=flora2'),read('data/index.json')]);
  const rows = (await Promise.all(index.groups.map(g => read('data/'+g.file)))).flat()
    .sort((a,b)=>a[0].localeCompare(b[0]) || a[4].localeCompare(b[4]));
  const statuses = Object.keys(cfg.meanings);
  const names = [...new Set(rows.map(r=>r[0]))];
  const regions = [...new Set(rows.flatMap(places))].sort();
  const mapped = rows.filter(r=>places(r).length).length;
  for (const [key,list] of [['group',statuses],['region',regions],['other',regions],['facet',[...new Set(rows.map(r=>r[2]))].sort()]]) {
    for (const v of list) fields[key].add(new Option(v,v));
  }
  $('names').append(...names.map(name=>new Option(name,name)));
  let page = 0, found = [], area = 'both';
  const region = fields.region, other = fields.other;
  const preferred = [...new Set(cfg.rangeExample ?? [])].filter(r=>regions.includes(r));
  const options = [...new Set([...preferred,...regions])];
  $('add-region').disabled = regions.length < 2;
  if (preferred.length === 2) {
    const [first,second] = preferred;
    const count = selection(rows,{region:first,other:second}).found.length;
    const params = new URLSearchParams({region:first,other:second,area:'both'});
    $('coasts').href = '?'+params+'#matches';
    $('cross-question').textContent = count+' federal '+(count===1?'listing':'listings')+
      ' with assessed ranges in both '+first+' and '+second;
    $('coasts').hidden = false;
  }
  function values() {return Object.fromEntries(keys.map(k=>[k,fields[k].value.trim()]));}
  function url(changes={}) {
    const p = new URLSearchParams();
    for (const [k,v] of Object.entries({...values(),...changes})) if (v) p.set(k,v);
    if (other.value) p.set('area',area);
    if (page) p.set('page',page+1);
    return location.pathname+(p.size?'?'+p:'')+'#matches';
  }
  const labels={q:'Keyword',facet:'Wildlife group',region:'Assessed range',other:'Second place',group:'Federal status'};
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
        if (k==='region' && other.value) {
          region.value=other.value;
          other.value='';
        }
        if (k==='region'||k==='other') area='both';
        update(true);
        (chips.querySelector('button') || status).focus({preventScroll:true});
      };
      return chip;
    }));
  }
  function showPair(counts) {
    const paired = Boolean(other.value);
    $('first-label').textContent = paired ? 'First place' : '2025 assessed range';
    $('other-label').hidden = $('pair').hidden = !paired;
    $('add-region').hidden = paired;
    for (const opt of region.options) opt.disabled = paired && opt.value===other.value;
    for (const opt of other.options) opt.disabled = Boolean(opt.value) && opt.value===region.value;
    if (!paired) return;
    const labels = {first:region.value+' alone',both:'Both places',second:other.value+' alone'};
    $('scope').textContent='2025 assessed ranges · '+region.value+' and '+other.value;
    for (const button of $('areas').children) {
      const id=button.dataset.area;
      button.replaceChildren(el('strong',counts[id]),el('span',labels[id]));
      button.setAttribute('aria-pressed',String(id===area));
    }
  }
  function draw() {
    const filters = values();
    const result = selection(rows,{...filters,area},cfg.aliases);
    showPair(result.areas);
    $('csv').disabled = !result.found.length;
    $('copy').textContent='Copy link';
    found = result.found;
    page = Math.max(0,Math.min(page,Math.ceil(found.length/take)-1));
    $('heading').textContent = filters.other ? 'Compare ranges' :
      Object.values(filters).some(Boolean) ? 'Matching listings' : 'All federal listings';
    const n = found.length, start = page*take;
    $('tally').textContent=n.toLocaleString('en-CA');
    showFilters(filters);
    status.textContent = n ? n+' matching '+(n===1?'entry':'entries')+(n>take?' · Showing '+(start+1)+'–'+Math.min(start+take,n):'') :
      'No matches. Clear a filter or try a shorter name. A missing range can also hide an entry.';
    if (!n && filters.other) status.textContent='No matches for this part of the comparison. Select a different range above or clear a filter.';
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
      'The 2025 range filter excludes missing and historical ranges. Status is federal.' :
      '';
    $('coverage').textContent='Keywords can match historical ranges. Each separately listed population counts once. The place filter uses broad ranges in the 2025 report. '+mapped+' of '+rows.length+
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
    if (other.value && (!region.value || region.value===other.value)) {
      invalid.push('other');other.value='';
    }
    if (p.has('area') && !(other.value && ['first','second','both'].includes(p.get('area')))) invalid.push('area');
    area=other.value && ['first','second'].includes(p.get('area')) ? p.get('area') : 'both';
    page=/^[1-9]\d*$/.test(p.get('page')) ? Number(p.get('page'))-1 : 0;
    draw();
    if(invalid.length)status.prepend('An unknown filter was cleared. ');
  }
  window.addEventListener('popstate',restore);
  for(const k of keys) fields[k].addEventListener(k==='q'?'input':'change',()=>{
    if (!region.value) other.value='';
    if (k==='region'||k==='other') area='both';
    update();
    if (k==='other' && !other.value) $('add-region').focus({preventScroll:true});
  });
  $('add-region').onclick=()=>{
    if (!region.value) region.value=options[0];
    other.value=options.find(value=>value!==region.value);
    area='both';
    update(true);
    other.focus({preventScroll:true});
  };
  $('stop').onclick=()=>{
    other.value='';
    update(true);
    $('add-region').focus();
  };
  for (const button of $('areas').children) button.onclick=()=>{
    area=button.dataset.area;
    update(true);
  };
  $('copy').onclick=async()=>{
    const target=$('share').href;
    try {
      await navigator.clipboard.writeText(target);
      if ($('share').href===target) $('copy').textContent='Link copied';
    } catch {
      $('share').classList.remove('sr');
      $('share').focus();
    }
  };
  $('csv').onclick=()=>{
    const csv=listingsCsv(found,cfg,index);
    const href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}));
    const a=link('CSV',href);
    a.download='sara-atlas-listings.csv';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(href),30000);
  };
  $('form').onsubmit=e=>{e.preventDefault();update(true,true);};
  $('clear').onclick=()=>{for(const k of keys)fields[k].value='';update(true);fields.q.focus();};
  $('surprise').disabled=false;
  $('surprise').onclick=()=>{
    const choices=names.filter(v=>v!==fields.q.value);
    for(const k of keys)fields[k].value='';
    fields.q.value=choices[Math.floor(Math.random()*choices.length)]||names[0];
    update(true,true);
  };
  for(const [id,step] of [['prev',-1],['next',1]])$(id).onclick=()=>{
    page+=step;update(true,true,true);status.focus();
  };
  $('share').classList.add('sr');
  restore();
  if(location.hash==='#matches')$('matches').focus();
}
main().catch(()=>{status.textContent='Could not load the listings. Reload or browse the saved lists below.';});
