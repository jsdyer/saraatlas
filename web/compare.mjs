import {fold} from './model.mjs';
const $ = id => document.getElementById(id);
const form = $('compare');
const keys = ['q','status','kind','scope'];
const records = [...$('assessments').children].map(node=>({node, text:fold(node.dataset.search)}));
const step = 30;
let limit = step;
const aliases = {orca:'killer whale',orcas:'killer whale',flycatchers:'flycatcher',grizzlies:'grizzly', 'gray flycatcher':'grey flycatcher'};

function draw(historyMode, jump=false) {
  const params = new URLSearchParams();
  for (const k of keys) {
    const value = form.elements.namedItem(k).value.trim();
    if (value) params.set(k,value);
  }
  let query = fold(params.get('q')||'');
  if (Object.hasOwn(aliases,query)) query = aliases[query];
  const statusWord = [...form.elements.namedItem('status').options].find(o=>o.value && fold(o.value)===query)?.value;
  if (statusWord) query='';
  const words = query.split(/\s+/).filter(Boolean);
  const counts = new Map();
  let n = 0;
  for (const {node,text} of records) {
    const show = (!statusWord || node.dataset.status===statusWord) && keys.slice(1).every(k=>!params.has(k) || params.get(k)===node.dataset[k]) &&
      words.every(word=>text.includes(word));
    if (show) {
      n++;
      const status = node.dataset.status;
      counts.set(status,(counts.get(status)||0)+1);
    }
    node.hidden = !show || n>limit;
  }
  $('total').textContent = n ? n.toLocaleString('en-CA')+' matching assessment'+(n===1?'':'s')+
    (limit<n?' · Showing '+limit:'') : 'No matching assessments';
  $('mix').textContent = n ? [...counts].map(([status,count])=>status+' · '+count).join('    /    ') :
    'Try a shorter name or clear a filter. The report covers selected wildlife. A missing name does not mean it is safe or extinct.';
  $('more').hidden = n<=limit;
  $('more').textContent = 'Show '+Math.max(0,Math.min(step,n-limit))+' more';
  const url = location.pathname+(params.size?'?'+params:'');
  $('share').href = url+'#found';
  if (historyMode) history[historyMode](null,'',url+(jump?'#found':''));
  if (jump) $('found').focus();
}
function restore() {
  const params = new URLSearchParams(location.search);
  for (const key of keys) {
    const field = form.elements.namedItem(key);
    field.value = params.get(key)||'';
    if (!field.value) field.value='';
  }
  limit = step;
  draw(null);
}
form.hidden = false;
$('edit').hidden = false;
form.oninput = () => {limit=step;draw('replaceState');};
form.onsubmit = e => {e.preventDefault();draw('pushState',true);};
form.onreset = event => {
  event.preventDefault();
  for (const k of keys) form.elements.namedItem(k).value = '';
  limit = step;
  draw('pushState');
  form.elements.namedItem('q').focus();
};
$('more').onclick = () => {
  const old = [...document.querySelectorAll('#assessments li:not([hidden])')].length;
  limit += step;
  draw(null);
  const first = document.querySelectorAll('#assessments li:not([hidden])')[old];
  if (first) {first.tabIndex=-1;first.focus();}
};
window.addEventListener('popstate',restore);
restore();
