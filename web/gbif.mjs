// GBIF's taxonomy lookup and CC0 occurrence counts are independent of extinction risk.
export function exactKey(data, name) {
  const u=data?.usage;
  if (data?.diagnostics?.matchType !== 'EXACT' || u?.canonicalName !== name ||
      u?.rank !== 'SPECIES' || u?.status !== 'ACCEPTED' || !/^\d+$/.test(u.key)) {
    throw new Error('GBIF has no exact accepted species match for this name. Try another species.');
  }
  return String(u.key);
}

export function recordQuery(key, country, start, end) {
  if (!/^\d+$/.test(key) || !/^(?:[A-Z]{2})?$/.test(country) ||
      !Number.isInteger(start) || !Number.isInteger(end) || end < start || end-start>9) {
    throw new Error('Check the country code and year.');
  }
  return new URLSearchParams({taxonKey:key, ...(country && {country}),
    year:start===end?start:start+','+end, occurrenceStatus:'PRESENT', license:'CC0_1_0'});
}

export function annualCounts(data, end) {
  const invalid=()=>{throw new Error('GBIF did not return a complete set of annual totals. Try again later.');};
  const counts = new Map(Array.from({length:10},(_,i)=>[end-9+i,0]));
  const buckets = data.facets?.find(f=>f.field==='YEAR')?.counts;
  if (!Array.isArray(buckets) && data.count!==0) invalid();
  const seen=new Set();
  let total=0;
  for (const {name,count} of buckets || []) {
    const year = Number(name);
    if (!counts.has(year) || seen.has(year) || !Number.isSafeInteger(count) || count<0) invalid();
    seen.add(year);
    counts.set(year,count);
    total+=count;
  }
  if (total!==data.count) invalid();
  return [...counts];
}

export async function records(name, country, end, signal) {
  const base='https://api.gbif.org/';
  const read=async path=>{
    const response=await fetch(base+path,{signal,credentials:'omit',referrerPolicy:'no-referrer'});
    if(!response.ok) throw new Error('GBIF could not complete the lookup. Check the country and try again later.');
    return response.json();
  };
  const data=await read('v2/species/match?'+new URLSearchParams({scientificName:name}));
  const key=exactKey(data,name);
  const path='v1/occurrence/search?'+recordQuery(key,country,end-9,end)+'&limit=0&facet=year&facetLimit=10';
  const payload=await read(path);
  return {key,total:payload.count,annual:annualCounts(payload,end),source:base+path};
}
