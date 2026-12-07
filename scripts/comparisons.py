"""Publish readable comparisons alongside the separate federal legal search."""
from collections import Counter
from html import escape as esc
from urllib.parse import urlencode
from assessments import TABLES
import populations

EXPLORER = 'assessments'
SCOPES = ['Species', 'Subspecies or local form', 'Named population']
STATUSES = [item[0] for item in TABLES.values()]
EDITION = 'COSEWIC · Canada · May 2025 edition'
CAUTION = ('These are scientific assessments. Check Schedule 1 separately for federal law. '
           'Each row covers exactly the wildlife named. Assessment dates vary. '
           'A missing name says nothing about its safety, and Data Deficient means there was too little evidence to decide.')


def link(url, label):
    return f'<a href="{esc(url)}">{esc(label)}</a>'


def nav(guides):
    return '<nav class="trail" aria-label="Wildlife comparisons">' + ''.join(
        link('../'+g['slug']+'/', g['label']) for g in guides
    ) + link('../populations/', 'Compare two populations') + link('../assessments/', 'Search all assessments') + '</nav>'


def record(row):
    name, pop, status = row['name'], row['population'], row['status']
    lost = status in ('Extinct', 'Extirpated')
    detail = pop or (row['scope'] if status == 'Extinct' else '')
    latin = f' · <i>{esc(row["latin"])}</i>' if row['latin'] else ''
    loss = ''
    if lost:
        event = 'Approximate loss date' if row['lost'][:1].isdigit() else 'Report note'
        loss = f'<p>{event} · {esc(row["lost"])}</p>' if row['lost'] else '<p>No disappearance date given.</p>'
    search = (link('../../?'+urlencode({'q':name})+'#matches', 'Compare federal listings under '+name)
              if row['has_law_name'] else '<small>No identical common name in this Schedule 1 file. Names and populations can differ.</small>')
    if row.get('pair') and pop:
        search += '<p>'+link(populations.href(name,pop),'Compare this population side by side')+'</p>'
    elif row['same_name'] > 1:
        search += '<p>'+link('../assessments/?'+urlencode({'q':name})+'#found',
                             'Compare populations of '+name)+'</p>'
    return (f'<li data-search="{esc(" ".join(row[k] for k in ("name","population","latin","places")))}" data-status="{esc(status)}" data-kind="{esc(row["kind"])}" data-scope="{esc(row["scope"])}">'
            f'<div><h3>{esc(name)}</h3><strong>{esc(detail)}</strong>'
            f'<p class="edition">{esc(row["kind"])}{latin}</p></div>'
            f'<div><span class="badge">{esc(status)}</span> · {esc(row["date"])}'
            f'<p>{"Historical range" if lost else "Reported range"} · {esc(row["places"])}</p>'
            f'{loss}{search}</div></li>')


def matches(row, query):
    text = ' '.join(row[k] for k in ('name','population','latin','places')).casefold()
    return (all(w in text for w in query.get('q','').casefold().split())
            and all(not query.get(k) or row[k] == query[k] for k in ('status','kind','scope')))


def options(values):
    return ''.join(f'<option>{esc(v)}</option>' for v in values)


def counts(rows, field, labels, query=None):
    totals = Counter(row[field] for row in rows)
    plural = {'Named population':'Named populations', 'Subspecies or local form':'Subspecies or local forms'}
    return '<nav class="totals" aria-label="Compare by '+field+'">' + ''.join(
        link('../assessments/?'+urlencode({**(query or {}), field:label})+'#found', f'{totals[label]} · {plural.get(label,label)}')
        for label in labels if totals[label]) + '</nav>'


def publish(render, rows, guides, legal, named):
    names = {r[0].casefold() for r in legal}
    totals = Counter(r['name'] for r in rows)
    rows = [dict(r, pair=r['name'] in named, has_law_name=r['name'].casefold() in names, same_name=totals[r['name']]) for r in rows]
    if Counter(r['status'] for r in rows) != Counter(dict(TABLES.values())):
        raise ValueError('Assessment counts do not match the May 2025 tables')
    head = f'<p class="kicker">{EDITION}</p>'
    note = f'<p>{CAUTION} {link("#sources","Check the sources")}</p>'
    for g in guides:
        q = g['query']
        selected = [r for r in rows if matches(r,q)]
        if not selected:
            raise ValueError('Empty comparison '+g['slug'])
        source = link(*reversed(g['source'])) if g.get('source') else ''
        main = (head + '<h1>'+esc(g['title'])+'</h1><p class="intro">'+esc(g['intro'])+'</p>'
                + '<p>'+esc(g['detail'])+' '+source+'</p>')
        extinct = q.get('status') == 'Extinct'
        if extinct:
            selected.sort(key=lambda r: SCOPES.index(r['scope']))
            main += f'<h2>What disappeared in these {len(selected)} entries?</h2>'
            sizes = Counter(r['scope'] for r in selected)
            main += '<div class="split" aria-hidden="true">'+''.join(
                f'<span style="flex:{sizes[label]}">{sizes[label]}</span>' for label in SCOPES
            )+'</div>'
            main += counts(selected,'scope',SCOPES,q)
        if g.get('note'):
            main += '<p>'+esc(g['note'])+'</p>'
        main += nav(guides) + f'<h2>{len(selected)} assessments in the 2025 report</h2>'
        main += link('../assessments/?'+urlencode(q), 'Filter these assessments or try another name')
        main += note + '<ul class="wildlife">'+''.join(map(record,selected))+'</ul>'+nav(guides)
        render('results/'+g['slug']+'/',g['title'],g['intro'],main)
    title = 'Compare Canadian wildlife assessments'
    intro = ('Search extinct wildlife, species lost from Canada, populations at risk and animals or plants '
             'assessed as Not at Risk. Try a broad name like flycatcher or salmon.')
    body = head + '<h1>'+title+'</h1><p class="intro">'+intro+'</p>'+nav(guides)
    body += counts(rows,'status',STATUSES)
    body += '<details><summary>What do these seven labels mean?</summary><dl>'+''.join(
        f'<dt><b>{esc(s)}</b></dt><dd>{esc(populations.MEANINGS[s])}</dd>' for s in STATUSES)+'</dl></details>'
    body += f'''<form id="compare" role="search" hidden>
<label>Name or place<input name="q" type="search" placeholder="Try flycatcher or Ontario"></label>
<label>Scientific assessment<select name="status"><option value="">All assessments</option>{options(STATUSES)}</select></label>
<label>Wildlife group<select name="kind"><option value="">All groups</option>{options(sorted(set(r['kind'] for r in rows)))}</select></label>
<label>What was assessed?<select name="scope"><option value="">Any entry</option>{options(['Named population','No separate population named','Species','Subspecies or local form'])}</select></label>
<div class="buttons"><button>Show matches</button><button type="reset" class="secondary">Clear filters</button><a id="share" href="#found">Link to this selection</a></div></form>
<p>For the Extinct table, CoolCode also separates species from subspecies and local forms. For the other tables, an entry with no separate population named can still cover a subspecies. {link('../extinct/','See how we grouped extinct wildlife')}.</p>
{note}<noscript>All entries appear below in name order. Use your browser’s Find command or open a comparison above.</noscript>
<section id="found" tabindex="-1"><h2 aria-live="polite" id="total">{len(rows):,} assessments</h2>
<p id="mix"></p><a id="edit" href="#compare" hidden>Change filters ↑</a><ul class="wildlife" id="assessments">{''.join(map(record,rows))}</ul>
<button id="more" hidden>Show more</button></section><script type="module" src="../../compare.mjs"></script>'''
    render('results/'+EXPLORER+'/',title,intro,body)


def wider_terms(rows, legal):
    """Offer literal word comparisons only when several assessment names match."""
    from collections import defaultdict
    counts = defaultdict(int)
    for row in rows:
        for word in set(row['name'].casefold().split()):
            counts[word] += 1
    terms = {}
    for name in set(r[0] for r in legal):
        words = name.split()
        if len(words) > 2 and words[-1].casefold() == 'subspecies':
            words = words[:-2]
        if words and len(words[-1]) > 2 and counts[words[-1].casefold()] > 1:
            terms[name] = words[-1]
    return terms
