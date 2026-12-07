const select = document.querySelector('#species');
const groups = [...document.querySelectorAll('.population')];
const params = () => new URLSearchParams(location.search);
let active;
const pickers = ['First population','Compare with'].map(label=>{
  const field=document.createElement('label');
  field.textContent=label;
  const pick=document.createElement('select');
  const detail=document.createElement('div');
  field.append(pick);
  const column=document.createElement('div');
  column.append(field,detail);
  return {column,pick,detail};
});
const pair=document.createElement('div');
pair.className='pair';
pair.append(...pickers.map(p=>p.column));
const share=document.createElement('a');
share.textContent='Link to this pair';
const answer=document.createElement('p');
answer.setAttribute('role','status');
const name=row=>row.querySelector('h3').textContent;
const url=()=>{
  const q=new URLSearchParams({name:active.dataset.name,first:pickers[0].pick.value,second:pickers[1].pick.value});
  return '?'+q+'#'+encodeURIComponent(active.id);
};
function show(changed=-1) {
  const rows=[...active.querySelectorAll('.entries li')];
  const chosen=pickers.map(({pick})=>rows.find(row=>name(row)===pick.value));
  // If someone picks the opposite side, keep both selections by swapping them.
  if(changed>=0 && chosen[0]===chosen[1]) {
    const other=1-changed;
    pickers[other].pick.value=pickers[changed].detail.querySelector('h3').textContent;
    chosen[other]=rows.find(row=>name(row)===pickers[other].pick.value);
  }
  pickers.forEach(({detail},i)=>{
    const copy=chosen[i].cloneNode(true);
    detail.dataset.status=copy.dataset.status;
    detail.replaceChildren(...copy.children);
  });
  const [a,b]=chosen.map(r=>r.dataset.status);
  answer.textContent=a===b?'Both populations were assessed as '+a+'.':a+' and '+b+' apply to different populations. Read each date before comparing them.';
  share.href=url();
  if(changed>=0)history.pushState(null,'',url());
}
function choose(group,query) {
  active=group;
  select.value=active.dataset.name;
  groups.forEach(g=>g.hidden=g!==active);
  const list=active.querySelector('.entries');
  const rows=[...list.children];
  const left=rows.find(r=>name(r)===query.get('first'))||rows[0];
  const right=rows.find(r=>r!==left && name(r)===query.get('second'))||
    rows.find(r=>r.dataset.status!==left.dataset.status)||rows.find(r=>r!==left);
  pickers.forEach(({pick},i)=>{
    pick.replaceChildren(...rows.map(r=>new Option(name(r),name(r))));
    pick.value=name(i?right:left);
  });
  if(!list.closest('details')){
    const details=document.createElement('details');
    const summary=document.createElement('summary');
    summary.textContent='Read all '+rows.length+' population assessments';
    list.before(details);
    details.append(summary,list);
  }
  list.closest('details').before(pair,answer,share);
  show();
}
function restore(){
  const query=params();
  choose(groups.find(g=>g.dataset.name===query.get('name'))||groups[0],query);
}
pickers.forEach(({pick},i)=>pick.onchange=()=>show(i));
select.onchange=()=>{
  choose(groups.find(g=>g.dataset.name===select.value),new URLSearchParams());
  history.pushState(null,'',url());
};
window.addEventListener('popstate',restore);
restore();
document.querySelector('#pick-name').hidden=false;
