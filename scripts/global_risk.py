"""Compare individual Canadian units with a separately assessed global species."""
from collections import Counter
from html import escape as esc
import re
from urllib.parse import urlencode

from comparisons import link, STATUSES
from populations import href
from red_list import CATEGORIES, names

TITLE = 'How does risk in Canada compare with global extinction risk?'
DESCRIPTION = ('Compare the IUCN Red List category for a species with the COSEWIC assessments '
               'of its Canadian populations. Explore occurrence records by year with GBIF.')


def options(pairs):
    return ''.join(f'<option value="{esc(value)}">{esc(label)}</option>' for value, label in pairs)


def population(row, pairs):
    status = row['status']
    common = row['name']
    compare = ' · ' + link(href(common, row['population']), 'Compare a pair') if common in pairs else ''
    place = 'Historical range' if status in ('Extinct', 'Extirpated') else 'Reported range'
    return f'''<li data-status="{esc(status)}"><div><strong>{esc(row['population'])}</strong>
<small>{esc(common)} · {place} · {esc(row['places'])}</small></div>
<div><b class="badge">{esc(status)}</b> · {esc(row['date'])}{compare}</div></li>'''


def card(name, title, rows, entry, report, pairs):
    code = entry['category'] if entry else ''
    if entry:
        if code not in CATEGORIES or not re.fullmatch(r'https://www\.iucnredlist\.org/species/\d+/\d+', entry['citation']):
            raise ValueError('Invalid category or assessment link')
        world = f'<strong>{esc(CATEGORIES[code])}</strong>' + link(entry['citation'], 'Read the IUCN assessment')
        if code == 'DD':
            world += '<small>Too little evidence to judge extinction risk worldwide.</small>'
    else:
        world = ('<strong>No exact match</strong><small>Global risk unknown here. A name may have changed.</small>'
                 + link('https://www.iucnredlist.org/search?'+urlencode({'query': name, 'searchType':'species'}), 'Search IUCN'))
    counts = Counter(row['status'] for row in rows)
    bars = ''.join(
        f'<a data-status="{esc(status)}" href="#{name.replace(" ", "-")}-rows">'
        f'<span>{esc(status)}</span><span class="extent"><i style="width:{100*counts[status]/len(rows):.2f}%"></i></span>'
        f'<b>{counts[status]}</b></a>' for status in STATUSES if counts[status])
    evidence = ''.join(population(row, pairs) for row in rows)
    slug = name.replace(' ', '-')
    noun = 'population' if len(rows) == 1 else 'populations'
    return f'''<article class="world-entry" id="{slug}" data-latin="{esc(name)}" data-category="{esc(code)}">
<h2>{esc(title)} <i>{esc(name)}</i></h2>
<div class="risk-split"><div class="world-side"><h3>Worldwide · One species</h3>{world}</div>
<div class="ca-side"><h3>Canada · {len(rows)} named {noun}</h3>{bars}
<small>Full bar = {len(rows)} {noun}. Pick a bar to inspect the rows.</small></div></div>
<div class="report-line"><span>COSEWIC · May 2025 · Assessment dates below</span>
{link(report, 'Source tables 6–9')}</div>
<ul class="ca-rows" id="{slug}-rows">{evidence}</ul>
{link('../assessments/?'+urlencode({'q': name})+'#found','See the Canadian assessments')}</article>'''


def page(rows, capture, report, pairs, examples):
    cats = capture['categories']
    if sorted(cats) != names(rows) or not cats:
        raise ValueError('Refresh Red List categories for the current Canadian edition.')
    grouped = {name: [row for row in rows if row['population'] and row['latin'] == name] for name in cats}
    titles = {name: ' / '.join(sorted({row['name'] for row in items})) for name, items in grouped.items()}
    # Use the Parks Canada spelling for this fused common name in the source report.
    if titles.get('Urophycis tenuis') == 'HakeWhite,':
        titles['Urophycis tenuis'] = 'White Hake'
    ordered = sorted(cats, key=titles.get)
    if not all(n in ordered for n in examples) or not examples:
        raise ValueError('Choose global examples with a binomial and named population.')
    ordered.insert(0, ordered.pop(ordered.index(examples[0])))
    cards = ''.join(card(n, titles[n], grouped[n], cats[n], report, pairs) for n in ordered)
    samples = ''.join(link('?'+urlencode({'species': n}), titles[n]) for n in examples)
    categories = [(code, label) for code, label in CATEGORIES.items()
                  if any(v and v['category'] == code for v in cats.values())]
    matched = sum(map(bool, cats.values()))
    if matched < len(cats):
        categories.append(('unmatched', 'No exact match'))
    statuses = [(s, s) for s in STATUSES if any(row['status'] == s for g in grouped.values() for row in g)]
    version = esc(capture['version'])
    checked = esc(capture['checked_at'][:10])
    return f'''<p class="kicker">SARA Atlas · Canada and the world</p>
<h1>One species, different risks</h1>
<p class="intro">Compare global IUCN risk with Canadian population assessments. <a id="jump-records" hidden href="#occurrences">Chart ten years of GBIF records</a></p>
<p data-coolcode-commitments><small>No CoolCode account · No ads · <a href="/about/#our-commitments">How CoolCode works</a></small></p>
<div id="world-controls" hidden>
<div class="world-filters">
<label>Search names or places<input type="search" id="find-world" placeholder="Try whale or Yukon"></label>
<label>Global category<select id="world-code"><option value="">All categories</option>{options(categories)}</select></label>
<label>Canadian status<select id="canada-code"><option value="">Any assessment</option>{options(statuses)}</select></label>
<label>Choose a species<select id="pick-world">{options((n,titles[n]) for n in ordered)}</select></label>
<button type="button" id="random-world">Surprise me</button>
<button type="button" id="clear-world" class="secondary">Reset</button>
</div>
<div class="report-line"><span id="world-count" role="status"></span><a id="world-share" href=".">Link to this view</a></div>
</div>
<nav class="trail" id="world-examples" aria-label="Examples">{samples}</nav>
<p class="edition">IUCN Red List {version} · Edition checked {checked}</p>
<noscript>Use Find to locate a common or scientific name below.</noscript>
<div id="world-cards">{cards}</div>
<section id="occurrences" class="scope-note" hidden>
<h2>When was <span id="record-name"></span> recorded?</h2>
<p>Compare a decade of public records for this species. Loading a chart sends the scientific name, years and area to GBIF. Counts reflect reporting effort and may include repeat records of one animal or plant.</p>
<form id="record-form">
<label>Area<select id="record-area"><option value="CA">Canada</option><option value="">Worldwide</option><option value="other">Another country</option></select></label>
<label hidden>Two-letter country code<input id="record-country" pattern="[a-zA-Z]{{2}}" placeholder="e.g. GB"></label>
<label>Last year<input id="record-year" type="number" min="1610" required></label>
<button>Load GBIF chart</button></form>
<p id="record-status" role="status"></p>
<div id="record-chart"></div>
<small>Global Biodiversity Information Facility (GBIF) · Only CC0 records marked present. These counts cannot measure population size or extinction risk. No observation locations are loaded.</small>
</section>
<h2>What can I compare?</h2>
<p>This view covers {sum(map(len, grouped.values()))} named populations with two-part scientific names in the 2025 COSEWIC report. {matched} of {len(cats)} names matched a single latest global category. Each Canadian count covers one named assessment. Places include historical ranges. The filters find species, then show all their populations for context.</p>
<p>Names must match exactly. Taxonomic boundaries and assessment dates can differ. Check the original assessments before interpreting a contrast. The Canadian categories are scientific assessments. <a href="../../">Check federal legal listings separately.</a></p>
<p>IUCN {version[:4]}. <a href="https://www.iucnredlist.org/">IUCN Red List of Threatened Species.</a> Version {version}. <a href="https://www.iucnredlist.org/terms/terms-of-use">Terms of use</a>.</p>
<script type="module" src="../../world.mjs"></script>'''
