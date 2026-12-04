const counts=JSON.parse(document.getElementById('counts').textContent);
const select=document.getElementById('kind'), list=document.querySelector('.ranking');
const rows=Array.from(list.children);
const total=values=>Object.values(values||{}).reduce((sum,n)=>sum+n,0);
function draw(){
  const facet=select.value, byPlace=counts[facet];
  const maximum=Math.max(1,...Object.values(byPlace).map(total));
  document.getElementById('chart-title').textContent=(facet||'All groups')+' · Listed entries per region';
  for(const row of rows){
    const region=row.dataset.place, values=byPlace[region]||{};
    const params=new URLSearchParams({region});
    if(facet)params.set('facet',facet);
    const url='../../?'+params;
    row.querySelector('.place').href=url+'#matches';
    row.querySelector('b').textContent=total(values);
    for(const bar of row.querySelectorAll('.track span'))bar.style.width=100*(values[bar.dataset.status]||0)/maximum+'%';
    for(const link of row.querySelectorAll('nav a')){
      const group=link.dataset.status;
      link.textContent=group+' · '+(values[group]||0);
      link.href=url+'&'+new URLSearchParams({group})+'#matches';
    }
  }
  rows.sort((a,b)=>total(byPlace[b.dataset.place])-total(byPlace[a.dataset.place])||a.dataset.place.localeCompare(b.dataset.place));
  list.append(...rows);
}
const requested=new URLSearchParams(location.search).get('facet');
select.value=Object.hasOwn(counts,requested)?requested:'';
select.onchange=()=>{
  history.replaceState(null,'',location.pathname+(select.value?'?'+new URLSearchParams({facet:select.value}):''));
  draw();
};
document.getElementById('choose').hidden=false;
draw();
