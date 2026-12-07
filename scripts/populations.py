"""Compare only explicitly named populations under an identical published common name."""
from collections import Counter, defaultdict
from html import escape as esc
from urllib.parse import urlencode, quote

TITLE = 'Can the same animal have different risk ratings in Canada?'
DESCRIPTION = ('Compare two populations of a Canadian animal or plant. See how their assessed risks, dates and ranges differ, from resident orcas to grizzlies and salmon.')
MEANINGS = {
    'Extinct': 'This particular group had disappeared everywhere.',
    'Extirpated': 'This group had disappeared from the wild in Canada but survived elsewhere.',
    'Endangered': 'This group faced an immediate risk of disappearing from Canada or dying out entirely.',
    'Threatened': 'This group was likely to become Endangered if the pressures on it continued.',
    'Special Concern': 'Its biology and the threats it faced could put this group at greater risk.',
    'Not at Risk': 'Assessors found no extinction risk for this group under conditions at the time.',
    'Data Deficient': 'There was too little evidence to decide. The risk remains uncertain in this assessment.',
}


def groups(rows):
    named = defaultdict(list)
    for row in rows:
        if row['population']:
            named[row['name']].append(row)
    result = {}
    for name, items in sorted(named.items()):
        if len(items) < 2:
            continue
        if len(set(x['population'] for x in items)) != len(items):
            raise ValueError('Review duplicate population names for '+name)
        result[name] = items
    return result


def anchor(name):
    return "-".join(name.lower().split())


def href(name, population=''):
    query = {'name': name}
    if population:
        query['first'] = population
    return '../populations/?'+urlencode(query)+'#'+quote(anchor(name),safe='')


def entry(r):
    status = r['status']
    place = 'Historical range' if status in ('Extinct','Extirpated') else 'Reported range'
    lost = '<p>Loss or last report · '+esc(r['lost'])+'</p>' if r['lost'] else ''
    return (f'<li data-status="{esc(status)}"><h3>{esc(r["population"])}</h3>'
            f'<p><strong class="badge">{esc(status)}</strong> · {esc(r["date"])}</p>'
            f'<p>{MEANINGS[status]}</p><p><b>{place}</b> · {esc(r["places"])}</p>{lost}</li>')


def section(name, items):
    counts = Counter(x['status'] for x in items)
    dots = ''.join(f'<li data-status="{s}"><b>{n}</b> {s} <span aria-hidden="true">{"<i></i>"*n}</span></li>'
                   for s in MEANINGS if (n:=counts[s]))
    study = '../assessments/?'+urlencode({'q':name})+'#found'
    return (f'<section class="population" id="{esc(anchor(name))}" data-name="{esc(name)}"><h2>{esc(name)}</h2>'
            f'<p>{len(items)} named populations · One square per assessment</p><ul class="dots">{dots}</ul>'
            f'<ol class="entries">{"".join(map(entry,items))}</ol>'
            f'<p><a href="{study}">Search all assessments for {esc(name)}</a> · '
            f'<a href="../../?{urlencode({"q":name})}#matches">Check federal listings separately</a> · <a href="#choices">Choose another name ↑</a></p></section>')


def page(named, examples):
    if not examples or any(x not in named for x in examples):
        raise ValueError('Choose population examples from the current assessment report')
    first = examples[0]
    mixed = sum(len(set(r['status'] for r in items))>1 for items in named.values())
    shortcuts = ''.join(f'<a href="{esc(href(n))}">{esc(n)}</a>' for n in examples)
    options = ''.join(f'<option value="{esc(n)}">{esc(n)} ({len(items)})</option>' for n,items in named.items())
    cards = ''.join(section(n,named[n]) for n in [first]+[k for k in named if k!=first])
    return f'''<p class="kicker">SARA Atlas · COSEWIC · May 2025 report</p>
<h1>One name, different risks</h1>
<p class="intro">In British Columbia, scientists assessed southern resident killer whales as Endangered and northern residents as Threatened in December 2023. A shared range can contain distinct groups.</p>
<nav class="trail" id="choices" aria-label="Try a comparison">{shortcuts}</nav>
<label id="pick-name" hidden>Choose a common name<select id="species">{options}</select></label>
<noscript>Use Find to jump to a name. All populations and dates appear below.</noscript>
<div id="pairs">{cards}</div>
<aside class="scope-note"><h2>How often do the labels differ?</h2>
<p>Of the <b>{len(named)} common names</b> with two or more explicitly named populations in these tables, <b>{mixed}</b> have more than one assessment category. This includes cases with too little evidence to judge risk.</p>
<p>These are selected assessments. Each square counts one entry, regardless of how many individuals it represents. Dates can differ. A past range cannot establish where you would find wildlife today.</p>
<p>For example, COSEWIC used to assess northern and southern resident killer whales together. In 2001 it split that assessment, so each group could have its own status. See the killer whale assessment history in the <a href="#sources">2025 report</a>.</p>
<p>Compare a different kind of distinction in <a href="../flycatchers/">three flycatcher species</a>, or see <a href="../extinct/">what disappeared when a population went extinct</a>.</p></aside>
<script type="module" src="../../populations.mjs"></script>'''
