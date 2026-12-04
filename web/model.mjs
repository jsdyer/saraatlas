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

export function selection(rows, {q='', facet='', region='', group=''}, aliases={}) {
  const key = fold(q.trim());
  const term = Object.hasOwn(aliases, key) ? aliases[key] : q;
  const pool = selectRows(rows,term,facet,2,r => !region || places(r).includes(region));
  const counts = new Map();
  for (const r of pool) counts.set(r[1], (counts.get(r[1]) || 0) + 1);
  return {counts, total:pool.length, found:pool.filter(r => !group || r[1] === group)};
}
