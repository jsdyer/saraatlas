import {records,recordQuery} from './gbif.mjs';

const el=id=>document.getElementById(id);
const cards=[...document.querySelectorAll('.world-entry')];
const find=el('find-world'), globalCode=el('world-code'), localCode=el('canada-code'), pick=el('pick-world');
const selectors=[find,globalCode,localCode,pick];
const species=cards.map(card=>({
  card, latin:card.dataset.latin, title:card.querySelector('h2').firstChild.textContent.trim(),
  rows:[...card.querySelectorAll('.ca-rows li')], bars:[...card.querySelectorAll('.ca-side a')],
}));
const form=el('record-form'), area=el('record-area'), year=el('record-year'), country=el('record-country');
const note=el('record-status'), chart=el('record-chart');
const normalize=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/\borcas?\b/g,'killer whale');
let matched=[], active, focusCode='', request;

function resetChart(){
  request?.abort();
  note.textContent='';
  chart.replaceChildren();
  form.querySelector('button').disabled=false;
}
function url(){
  const q=new URLSearchParams();
  for(const [key,value] of Object.entries({q:find.value,world:globalCode.value,canada:localCode.value,
                                         species:pick.value,rows:focusCode})) if(value) q.set(key,value);
  return q.size?'?'+q:location.pathname;
}
function sync(mode) {
  el('world-share').href=url();
  if(mode) history[mode+'State'](null,'',url());
}
function focusRows(status) {
  focusCode=active?.bars.some(b=>b.dataset.status===status)?status:'';
  if(!active)return;
  for(const bar of active.bars){
    bar.setAttribute('aria-current',String(bar.dataset.status===focusCode));
    bar.setAttribute('aria-label',bar.dataset.status+' · '+bar.lastElementChild.textContent+' · '+
      (bar.dataset.status===focusCode?'Show all populations':'Show these populations'));
  }
  for(const row of active.rows)row.hidden=Boolean(focusCode && row.dataset.status!==focusCode);
  active.card.querySelector('.ca-side small').textContent='Full bar = '+active.rows.length+
    (active.rows.length===1?' population. ':' populations. ')+(focusCode?'Pick the same bar to show all.':'Pick a bar to inspect those rows.');
}
function render(preferred,mode,status=''){
  const words=normalize(find.value.trim()).split(/\s+/);
  matched=species.filter(({card,rows,title,latin})=>{
    if(globalCode.value && globalCode.value!==(card.dataset.category||'unmatched'))return false;
    return rows.some(row=>{
      if(localCode.value && row.dataset.status!==localCode.value)return false;
      const fields=normalize(title+' '+latin+' '+row.firstElementChild.textContent);
      return words.every(w=>fields.includes(w));
    });
  });
  const next=matched.find(s=>s.latin===preferred)||matched[0];
  if(next!==active)resetChart();
  active=next;
  for(const item of species)item.card.hidden=item!==active;
  pick.replaceChildren(...matched.map(s=>new Option(s.title,s.latin)));
  pick.disabled=!active;
  el('random-world').disabled=matched.length<2;
  el('occurrences').hidden=!active;
  el('jump-records').hidden=!active;
  if(active){
    pick.value=active.latin;
    el('record-name').textContent=active.title;
  }
  el('world-count').textContent=active?matched.length+' of '+species.length+
    ' species in view. Showing '+active.title+'.':'No species match. Clear a filter or reset.';
  focusRows(status);
  sync(mode);
}
function restore(){
  const q=new URLSearchParams(location.search);
  find.value=q.get('q')||'';
  globalCode.value=q.get('world')||'';
  localCode.value=q.get('canada')||'';
  for(const sel of [globalCode,localCode]) if(sel.selectedIndex<0)sel.value='';
  render(q.get('species')||cards[0].dataset.latin,null,q.get('rows'));
}
function openSpecies(name){
  find.value=globalCode.value=localCode.value='';
  render(name,'push');
}
for(const link of el('world-examples').querySelectorAll('a'))link.onclick=e=>{
  if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
  e.preventDefault();
  openSpecies(new URL(link.href).searchParams.get('species'));
};
for(const item of species) for(const bar of item.bars) bar.onclick=e=>{
  e.preventDefault();
  focusRows(bar.dataset.status===focusCode?'':bar.dataset.status);
  sync('push');
};
for(const sel of selectors)sel.addEventListener(sel===find?'input':'change',()=>render(pick.value,sel===find?'replace':'push'));
el('random-world').onclick=()=>{
  const alternatives=matched.filter(s=>s!==active);
  render(alternatives[Math.floor(Math.random()*alternatives.length)].latin,'push');
};
el('clear-world').onclick=()=>openSpecies(cards[0].dataset.latin);
window.addEventListener('popstate',restore);

year.max=new Date().getUTCFullYear();
year.value=year.max-1;
function updateArea(){
  country.parentElement.hidden=area.value!=='other';
  country.required=!country.parentElement.hidden;
  country.disabled=!country.required;
}
area.onchange=updateArea;
form.oninput=resetChart;
const node=(tag,text)=>{const item=document.createElement(tag);item.textContent=text;return item;};
const link=(url,text)=>{const a=node('a',text);a.href=url;a.referrerPolicy='no-referrer';return a;};
form.onsubmit=async event=>{
  event.preventDefault();
  resetChart();
  const code=area.value==='other'?country.value.trim().toUpperCase():area.value;
  const region=code==='CA'?'Canada':code||'Worldwide';
  const last=Number(year.value);
  request=new AbortController();
  const controller=request;
  const timer=setTimeout(()=>controller.abort('timeout'),20000);
  note.textContent='Looking up the exact scientific name in GBIF…';
  form.querySelector('button').disabled=true;
  try{
    const {key,total,annual,source}=await records(active.latin,code,last,controller.signal);
    if(controller.signal.aborted)return;
    note.replaceChildren(link('https://www.gbif.org/species/'+key,active.latin),
      ' · '+region+' · '+(last-9)+'–'+last+' · '+total.toLocaleString('en-CA')+
      ' CC0 records marked present. '+(last===Number(year.max)?'This year is incomplete. ':''),
      link(source,'GBIF totals'));
    if(!total){note.append(' No matching records means no records in this selection. The species may still occur there.');return;}
    const peak=Math.max(...annual.map(([,n])=>n));
    chart.append(node('small','One bar per event year. The busiest year fills the scale. Select a year to open the matching GBIF records.'));
    for(const [y,n] of annual){
      const row=link('https://www.gbif.org/occurrence/search?'+recordQuery(key,code,y,y),'');
      const bar=node('i','');bar.style.width=(100*n/peak)+'%';
      const track=node('span','');track.className='extent';track.append(bar);
      row.append(node('span',String(y)),track,node('b',n.toLocaleString('en-CA')));
      chart.append(row);
    }
  }catch(error){
    if(controller.signal.aborted && controller.signal.reason!=='timeout')return;
    note.textContent=error.message?.startsWith('GBIF ')?error.message:'GBIF is unavailable. Try again later. The risk comparison still works.';
  }finally{
    clearTimeout(timer);
    if(request===controller) form.querySelector('button').disabled=false;
  }
};
updateArea();
restore();
el('world-controls').hidden=false;
