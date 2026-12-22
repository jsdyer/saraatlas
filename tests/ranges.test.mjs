import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {selection, listingsCsv} from '../web/model.mjs';
const read = name => JSON.parse(fs.readFileSync(new URL('../web/'+name,import.meta.url)));
const row = (places, population, status='Endangered', type='Range of occurrence') =>
  ['Tern',status,'Birds','Example',population,'','','',places,type];

test('a shared range requires the exact same listing even under one name',()=>{
  const rows=[row('Alpha','north'),row('Beta','south'),row('Gamma, Alpha, Beta','east','Threatened'),
    row('Alpha, Beta','historical','Extirpated','Historical range of occurrence'),
    row('Alpha, Beta','unknown','Special Concern',''),row('Alpha Bay','unrelated')];
  const pair={region:'Alpha',other:'Beta'};
  const r=selection(rows,pair);
  assert.deepEqual(r.areas,{first:1,both:1,second:1});
  assert.deepEqual(r.found,[rows[2]]);
  assert.deepEqual(selection(rows,{...pair,area:'first'}).found,[rows[0]]);
  assert.deepEqual(selection(rows,{...pair,area:'second'}).found,[rows[1]]);
  assert.deepEqual(selection(rows,{...pair,other:'Alpha'}).found,[rows[0],rows[2]]);
});

test('filter counts stay independent of the active range and status controls',()=>{
  const rows=[row('Alpha','north'),row('Alpha, Beta','east'),row('Alpha, Beta','west','Threatened')];
  const pair={region:'Beta',other:'Alpha',group:'Endangered',facet:'Birds',q:'tern'};
  const r=selection(rows,pair);
  assert.deepEqual(r.found,[rows[1]]);
  assert.equal(r.total,2);
  assert.equal(r.counts.get('Threatened'),1);
  assert.deepEqual(r.areas,{first:0,both:1,second:1});
  assert.deepEqual(selection(rows,{...pair,q:'north'}).areas,{first:0,both:0,second:1});
  assert.deepEqual(selection(rows,{...pair,facet:'Fish'}).areas,{first:0,both:0,second:0});
});

test('the opening comparison and ocean examples agree with each range in the published data',()=>{
  const config=read('config.json'), index=read('data/index.json');
  const rows=index.groups.flatMap(({file})=>read('data/'+file));
  for (const [region,other] of [config.rangeExample,['Pacific Ocean','Atlantic Ocean']]) {
    const inPlace=(row,place)=>row[9]==='Range of occurrence' && row[8].split(', ').includes(place);
    const r=selection(rows,{region,other});
    assert.ok(r.areas.both>0);
    assert.equal(r.areas.first+r.areas.both,rows.filter(row=>inPlace(row,region)).length);
    assert.equal(r.areas.second+r.areas.both,rows.filter(row=>inPlace(row,other)).length);
    assert.deepEqual(r.found,rows.filter(row=>inPlace(row,region)&&inPlace(row,other)));
  }
});

test('local CSV carries the edition, source links, population and quoted fields safely',()=>{
  const data=[row('Alpha, Beta','"North" group'), row('Beta','=1 + 1')];
  const config=read('config.json'),index=read('data/index.json');
  const lines=listingsCsv(data,config,index).trim().split('\r\n');
  assert.equal(lines.length,3);
  assert.ok(lines[1].includes(index.period));
  assert.ok(lines[1].includes(config.sources[3][1]));
  assert.ok(lines[1].includes('"""North"" group"'));
  assert.ok(lines[1].includes('"Alpha, Beta"'));
  assert.ok(lines[2].includes("'=1 + 1"));
});
