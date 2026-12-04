import test from 'node:test';
import assert from 'node:assert/strict';
import {selectRows,sourceLink} from '../web/model.mjs';
test('search supports new records, accents, extra words and exact facets',()=>{
 const rows=[['Montréal','QC','2023',51],['Halifax','NS','2025',17],['Other','QC','2025',27]];
 assert.deepEqual(selectRows(rows,'montreal 51','2023',2),[rows[0]]);
 assert.deepEqual(selectRows(rows,'','2025',2),rows.slice(1));
 assert.deepEqual(selectRows(rows,'other','',2),[rows[2]]);
});
test('external source links must use a public web scheme',()=>{
 assert.equal(sourceLink('javascript:alert(1)'),'');
 assert.equal(sourceLink('https://user:pw@example.org/'),'');
 assert.equal(sourceLink('https://example.org/'),'https://example.org/');
});
import {selection,places} from '../web/model.mjs';
test('one name may cover two federal statuses and the status buttons retain the other count',()=>{
 const rows=['Endangered','Threatened'].map(s=>['Killer Whale',s,'Mammals','Orcinus orca','Pacific','','','','British Columbia, Pacific Ocean','Range of occurrence']);
 const r=selection(rows,{q:'Orcas',region:'Pacific Ocean',group:'Endangered'},{orcas:'killer whale'});
 assert.equal(r.found.length,1);
 assert.equal(r.counts.get('Threatened'),1);
 assert.equal(selection(rows,{q:'orcinus Pacific'}).total,2);
 assert.equal(selection(rows,{facet:'Fish'}).total,0);
});
test('historical and uncertain ranges stay in nationwide results only',()=>{
 const old=['Ferret','Extirpated','Mammals','','','','','','Alberta','Historical range of occurrence'];
 assert.deepEqual(places(old),[]);
 assert.equal(selection([old],{region:'Alberta'}).total,0);
 assert.equal(selection([old],{q:'ferret'}).total,1);
 assert.deepEqual(places(old.slice(0,8)),[]);
});
