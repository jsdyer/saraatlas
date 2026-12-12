import test from 'node:test';
import assert from 'node:assert/strict';
import {exactKey, recordQuery, annualCounts} from '../web/gbif.mjs';

test('only exact accepted species can supply an occurrence query',()=>{
  const name='Example test';
  const data={usage:{key:123,canonicalName:name,rank:'SPECIES',status:'ACCEPTED'},diagnostics:{matchType:'EXACT'}};
  assert.equal(exactKey(data,name),'123');
  assert.throws(()=>exactKey(data,'Other name'));
  assert.throws(()=>exactKey({...data,diagnostics:{matchType:'FUZZY'}},name));
  assert.throws(()=>exactKey({...data,usage:{...data.usage,status:'SYNONYM'}},name));
});
test('year links and facet request agree on geographic and licensing filters',()=>{
  assert.equal(recordQuery(2,'',2022,2022).has('country'),false);
  assert.deepEqual(Object.fromEntries(recordQuery(2,'BR',2016,2025)),
    {taxonKey:'2',country:'BR',occurrenceStatus:'PRESENT',license:'CC0_1_0',year:'2016,2025'});
  assert.throws(()=>recordQuery(2,'other',2020,2022));
});
test('return all years including zero, reject missing, duplicated and out-of-range facets',()=>{
  const totals={count:6,facets:[{field:'YEAR',counts:[{name:'2024',count:6}]}]};
  assert.equal(annualCounts(totals,2025).length,10);
  assert.deepEqual(annualCounts(totals,2025).slice(-2),[[2024,6],[2025,0]]);
  assert.throws(()=>annualCounts({...totals,count:7},2025));
  assert.throws(()=>annualCounts(totals,2022));
  totals.facets[0].counts.push({name:'2024',count:0});
  assert.throws(()=>annualCounts(totals,2025));
});
