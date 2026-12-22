"""Build the accessible geographic comparison from the same listing rows as search."""
from collections import Counter
from html import escape as h
import json
from urllib.parse import urlencode, quote_plus


def places(row):
    return row[8].split(', ') if row[9] == 'Range of occurrence' and row[8] else []


def chart(rows, config, snap):
    labels = list(config['meanings'])
    if set(r[1] for r in rows) - set(labels):
        raise ValueError('Add a definition for the new Schedule 1 category')
    groups = [''] + sorted({r[2] for r in rows})
    counts = {g: {} for g in groups}
    for row in rows:
        for region in sorted(set(places(row))):
            for group in ('', row[2]):
                counts[group].setdefault(region, Counter())[row[1]] += 1
    national = counts['']
    largest = max(sum(c.values()) for c in national.values())
    mapped = sum(bool(places(r)) for r in rows)
    historic = sum(r[9] == 'Historical range of occurrence' for r in rows)
    entries = []
    for region in sorted(national, key=lambda r: (-sum(national[r].values()),r)):
        c = national[region]
        total = sum(c.values())
        target = '../../?' + urlencode({'region':region})
        segments = ''.join(f'<span data-status="{h(label)}" style="width:{100*c[label]/largest:.5f}%"></span>'
                           for label in labels)
        links = ''.join(f'<a data-status="{h(label)}" href="{h(target)}&amp;group={quote_plus(label)}#matches">{h(label)} · {c[label]}</a>'
                        for label in labels)
        entries.append(f'''<li data-place="{h(region)}"><a class="place" href="{h(target)}#matches">
          <span>{h(region)}</span><span class="track" aria-hidden="true">{segments}</span><b>{total}</b></a>
          <details><summary>Counts by status</summary><nav aria-label="{h(region)} by status">{links}</nav></details></li>''')
    legend = ''.join(f'<span data-status="{h(label)}">{h(label)}</span>'
                     for label in labels if any(c[label] for c in national.values()))
    options = ''.join(f'<option>{h(group)}</option>' for group in groups[1:])
    data = json.dumps(counts,ensure_ascii=False).replace('<',r'\u003c')
    return f'''<p class="kicker">SARA Atlas · 2025 assessed ranges</p>
<h1>Species at risk by region</h1>
<p class="intro">Where do federally listed populations occur? Select a place to see the names, or open its counts to explore one legal status.</p>
<p data-coolcode-commitments><small>No CoolCode account · No ads · <a href="/about/#our-commitments">How CoolCode works</a></small></p>
<p>We could place {mapped} of {len(rows)} federal entries. Another {historic} have historical ranges only and {len(rows)-mapped-historic} lack a unique range match. A population can appear in several places. Regions with fewer matches may have gaps in coverage.</p>
<noscript>Filtering requires JavaScript. You can still compare all regions below and <a href="../">read saved lists</a>.</noscript>
<label id="choose" hidden>Wildlife group<select id="kind"><option value="">All groups</option>{options}</select></label>
<div class="card comparison">
<h2 id="chart-title" aria-live="polite">All groups · Listed entries per region</h2>
<p class="edition">2025 ranges · {h(snap['period'])}</p>
<div class="legend">{legend}</div>
<ol class="ranking">{''.join(entries)}</ol></div>
<p>Bar length counts federal entries, including separate populations. Colours show federal status. These counts cannot measure how many individual animals or plants live there, or rank the health of a region.</p>
<p>To reproduce a count, open the region and check the population names against Schedule 1 and the corresponding range in the 2025 tables below. Historical ranges are excluded, so extirpated entries do not appear here.</p>
<p><a href="../../">Search all listings, including missing and historical ranges</a></p>
<script type="application/json" id="counts">{data}</script><script type="module" src="../../regions.mjs"></script>'''
