export function fold(value) {
  return String(value ?? '').normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase('en-CA');
}

export function selectRows(rows, query, facet, facetIndex, extra = () => true) {
  const words = fold(query).trim().split(/\s+/u).filter(Boolean);
  return rows.filter(row => (!facet || String(row[facetIndex]) === facet) && extra(row) &&
    (!words.length || words.every(word => fold(row.filter(cell => typeof cell !== 'string' ||
      !/^https?:\/\//i.test(cell)).join(' ')).includes(word))));
}

export function sourceLink(value) {
  try {
    const url = new URL(value);
    return ['http:', 'https:'].includes(url.protocol) && !url.username && !url.password ? url.href : '';
  } catch { return ''; }
}

export function places(row) {
  return row[9] === 'Range of occurrence' && row[8] ? row[8].split(', ') : [];
}

// Compare matched Schedule 1 entries. Two rows for different populations
// remain distinct even if their common and scientific names are identical.
export function rangePart(row,region,other) {
  const range = places(row);
  const first = range.includes(region), second = range.includes(other);
  return first && second ? 'both' : first ? 'first' : second ? 'second' : '';
}

export function selection(rows, {q='', facet='', region='', other='', area='both', group=''}, aliases={}) {
  const key = fold(q.trim());
  const term = Object.hasOwn(aliases, key) ? aliases[key] : q;
  const paired = region && other && region !== other;
  const areas = {first:0, both:0, second:0};
  const counts = new Map(), found = [];
  let total = 0;
  for (const row of selectRows(rows,term,facet,2)) {
    const matchesGroup = !group || row[1] === group;
    if (paired) {
      const part = rangePart(row,region,other);
      if (!part) continue;
      if (matchesGroup) areas[part]++;
      if (part !== area) continue;
    } else if (region && !places(row).includes(region)) continue;
    counts.set(row[1], (counts.get(row[1]) || 0) + 1);
    total++;
    if (matchesGroup) found.push(row);
  }
  return {counts, total, found, areas};
}

export function listingsCsv(rows,config,edition) {
  const quote = value => {
    const text = String(value ?? '');
    return '"' + (/^\s*[=+@-]/.test(text) ? "'" : '') + text.replaceAll('"','""') + '"';
  };
  const header = [...config.columns, 'Federal edition', 'Source check (UTC)', 'Schedule 1', 'COSEWIC 2025 ranges', 'Assessment source'];
  const sources = [0,3,1].map(i => config.sources[i][1]);
  return [header,...rows.map(row => [...config.columns.map((_,i)=>row[i]),edition.period,edition.checked_at,...sources])]
    .map(line => line.map(quote).join(',')).join('\r\n')+'\r\n';
}
