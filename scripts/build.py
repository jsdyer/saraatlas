"""Render searchable inputs, edition summaries and canonical result pages offline."""
from decimal import Decimal
from html import escape
import json
from pathlib import Path
from statistics import median
import shutil
from urllib.parse import urlencode
from xml.etree import ElementTree as ET
from search_metadata import add_search_metadata
from regions import chart
import populations
import global_risk
import comparisons

ROOT=Path(__file__).resolve().parents[1]
def esc(value):return escape(str(value),quote=True)
def link(url,text):return f'<a href="{esc(url)}">{esc(text)}</a>'
def fmt(value):return f'{value:,}' if isinstance(value,int) else str(value)
def read(path):return json.loads(path.read_bytes())
def match(row,p,c):
    if p.get('region') and (len(row) < 10 or row[9] != 'Range of occurrence' or p['region'] not in row[8].split(', ')):
        return False
    return (not p.get('group') or row[1]==p['group']) and (not p.get('facet') or str(row[c['facetIndex']]).casefold()==p['facet'].casefold()) and all(w in ' '.join(map(str,row)).casefold() for w in p.get('q','').casefold().split()) and (p.get('where') is None or row[p['where'][0]]==p['where'][1])

def highlights(rows,c):
    if not rows: return 'No matching records in this edition.'
    slug=c['id']
    if slug=='billclock':
        parts=[]
        for i,stage in [(6,'first to second reading'),(9,'first reading to royal assent')]:
            values=[r[i] for r in rows if isinstance(r[i],int)]
            if values: parts.append(f'The median from {stage} was {median(values):g} days across {len(values):,} bills with both dates.')
        return ' '.join(parts)
    if slug=='researchgrants':
        year=max(r[2] for r in rows)
        period=[r for r in rows if r[2]==year]
        total=sum(Decimal(r[7]) for r in period)
        return f'In fiscal year {year}, NSERC recorded {len(period):,} expenditures totalling CAD {total:,.2f} for this selection.'
    if slug=='pollutantledger':
        return f'{len(rows):,} facilities have reported releases in this selection. Their earliest release year is {min(r[6] for r in rows)} and their latest is {max(r[7] for r in rows)}.'
    if slug=='saraatlas':
        return f'This selection contains {len(rows):,} Schedule 1 entries, including separately listed populations. {sum(bool(r[6]) for r in rows):,} have a dated assessment matched in the Parks Canada export.'
    if slug=='consultationwatch':
        dates=sorted(r[4] for r in rows if r[4])
        if rows[0][1]=='Accepting input' and all(r[1]=='Accepting input' for r in rows) and dates:return f'{len(rows):,} consultations are accepting input in this capture. The earliest stated deadline is {dates[0]}.'
        return f'{len(rows):,} register entries match. Departments marked {sum(r[6]=="Recorded as published" for r in rows):,} of these as having a published report.'
    if slug=='terminalpulse':
        return ' '.join(f'{r[1]} in {r[3]}: {fmt(r[4])}. Change from the comparable 2019 period: {r[6] or "unavailable"}.' for r in rows[:2])
    return f'{len(rows):,} district results match across {len({r[1] for r in rows})} election editions. Candidate totals and the winning margin refer to each edition’s boundaries.'

def build(root=ROOT):
    web=root/'web'; c=read(web/'config.json');tool=read(root/'tool.json'); snap=read(web/'data/index.json')
    dist=root/'dist'
    if dist.is_symlink():raise ValueError('Unsafe output path')
    if dist.exists():shutil.rmtree(dist)
    shutil.copytree(web,dist)
    allrows=[]
    for group in snap['groups']:
        rows=read(web/'data'/group['file'])
        if len(rows)!=group['count'] or any(r[1]!=group['label'] for r in rows):raise ValueError('Group count or key mismatch')
        allrows.extend(rows)
    if len(allrows)!=snap['count'] or not allrows:raise ValueError('Incomplete snapshot')
    base='https://coolcode.ca'+tool['url'];paths=[]
    def render(route,title,desc,body):
        paths.append(route); prefix='../'*route.count('/') or './'; target=dist/route;target.mkdir(exist_ok=True,parents=True)
        sources=' · '.join(link(url,label) for label,url in c['sources'])
        related=' · '.join(link(url,label) for label,url in c['related'])
        shell=(web/'page.html').read_text()
        for token,value in {'TITLE':esc(title),'DESCRIPTION':esc(desc),'PREFIX':prefix,'CSS':prefix+'style.css','NAME':esc(c['name']),'TOOL':base,'BODY':body,'SOURCES':sources,'NOTE':esc(c['note']),'RELATED':related,'SLUG':tool['id'],'EDITION':esc(snap['period'])+' · Source checked '+esc(snap['checked_at'][:10]),'SOURCE_REPO':esc(tool['source'])}.items():
            shell=shell.replace('{{'+token+'}}',value)
        tabs = [('', 'Federal listings'), ('results/populations/', 'Populations'),
                ('results/global/', 'Canada & world'), ('results/regions/', 'Regions'),
                ('results/assessments/', 'Assessments'), ('results/', 'Saved lists')]
        markup = ''.join('<a href="' + prefix + slug + '"' + (' aria-current="page"' if slug == route else '')
                         + '>' + esc(label) + '</a>' for slug, label in tabs)
        nav='<nav class="atlas-tabs" aria-label="Explore SARA Atlas">'+markup+'</nav>'
        shell=shell.replace('<main>','<main>'+nav) if route else shell.replace('{{NAV}}',nav)
        if route:
            shell=shell.replace('</head>','<link rel="canonical" href="'+base+route+'"></head>')
        else:
            shell=add_search_metadata(shell,tool,category='ReferenceApplication')
        (target/'index.html').write_text(shell)
    guides = read(web/'comparisons.json')
    assessments = read(web/'data/assessments.json')
    named = populations.groups(assessments)
    red_list = read(root/'scripts/global-categories.json')
    render('results/global/', global_risk.TITLE, global_risk.DESCRIPTION,
           global_risk.page(assessments, red_list, c['inputs']['ranges'], named, c['globalExamples']))
    check = {k:red_list[k] for k in ('version','checked_at')}
    (dist/'data/global-check.json').write_text(json.dumps(check)+'\n')
    render('results/populations/',populations.TITLE,populations.DESCRIPTION,populations.page(named,c['populationExamples']))
    comparisons.publish(render, assessments, guides, allrows, named)
    guide_links = '<ul class="pages"><li>'+link(base+'results/global/',global_risk.TITLE)+'</li><li>'+link(base+'results/populations/',populations.TITLE)+'</li>'+''.join('<li>'+link(base+'results/'+g['slug']+'/',g['title'])+'</li>' for g in guides)+'</ul>'
    explore_link = link(base+'results/assessments/', 'Search all seven scientific assessment categories')
    chart_title='Compare species at risk by province, territory and ocean'
    chart_link=link(base+'results/regions/',chart_title)
    render('results/regions/',chart_title,'Explore 2025 Canadian wildlife ranges and compare federal listing counts by region, wildlife group and legal status.',chart(allrows,c,snap))
    def links():
        return '<ul class="pages">'+''.join('<li>'+link(base+'results/'+p['slug']+'/',p['title'])+'</li>' for p in c['pages'])+'</ul>'
    listings=[]
    for p in c['pages']:
        selected=[r for r in allrows if match(r,p,c)]
        if not selected:raise ValueError('Empty example: '+p['slug'])
        intro=highlights(selected,c)
        if p.get('region'):
            from collections import Counter
            counts = Counter(r[1] for r in selected)
            statuses = ', '.join(f'{count} {label}' for label, count in sorted(counts.items()))
            intro = (f'{len(selected)} Schedule 1 entries match a COSEWIC 2025 assessed range including '
                     f'{p["region"]}. Federal status counts are {statuses}.')
        query={k:p[k] for k in ['group','facet','q','region'] if p.get(k)}
        if p.get('where'):query['extra']=p['where'][1]
        if p.get('facet') and selected:query['facet']=selected[0][c['facetIndex']]
        url=base+('?'+urlencode(query) if query else '')+'#matches'
        columns=[0]+[i for i in c['show'] if i and i not in [10,11] and i!=c.get('detailFile')][:6]
        if p.get('region'): columns = [0, 1, 2, 3, 4, 8]
        table='<div class="scroll"><table><thead><tr>'+''.join('<th>'+esc(c['columns'][i])+'</th>' for i in columns)+'</tr></thead><tbody>'
        for row in selected[:25]:
            table+='<tr>'+''.join('<td>'+esc(fmt(row[i]) if row[i] not in ('',None) else '—')+'</td>' for i in columns)+'</tr>'
        table+='</tbody></table></div>'
        render('results/'+p['slug']+'/',p['title'],intro or c['description'],'<h1>'+esc(p['title'])+'</h1><p class="intro">'+esc(intro)+'</p><p>'+link(url,'Explore these records')+'</p><p>Showing '+str(min(len(selected),25))+' of '+fmt(len(selected))+' matching records.</p>'+table+'<p>'+explore_link+'</p><p>'+link(base+'results/','Browse all saved results')+'</p>')
        listings.append((p,intro))
    directory='<h1>'+esc(c['directoryTitle'])+'</h1><h2>Scientific assessments</h2><p>'+explore_link+'</p>'+guide_links+'<h2>Federal listings</h2><p>'+chart_link+'</p>'+''.join('<section><h2>'+link(base+'results/'+p['slug']+'/',p['title'])+'</h2><p>'+esc(intro)+'</p></section>' for p,intro in listings)
    render('results/',c['directoryTitle'],c['description'],directory)
    body=(web/'search.html').read_text()
    terms = json.dumps(comparisons.wider_terms(assessments, allrows),sort_keys=True)
    body=body.replace('{{CHECK}}',esc(snap['checked_at'][:10]))
    body=body.replace('{{RANGES}}',esc(c['sources'][3][1])).replace('{{LAW}}',esc(c['sources'][0][1]))
    body=body.replace('{{WIDER}}',esc(terms)).replace('{{PAIRS}}',esc(json.dumps(sorted(named))))
    for token,value in {'HEADING':esc(c['name']),'DESCRIPTION':esc(c['description']),'GROUP':esc(c['columns'][1]),'FACET':esc(c['columns'][c['facetIndex']]),'EXAMPLE':esc(c['example']),'RESULTS':links()+'<h2>Compare scientific assessments</h2><p>'+explore_link+'</p>'+guide_links,'TOTAL':fmt(snap['count']),'SNAP':esc(snap['period'])}.items():body=body.replace('{{'+token+'}}',value)
    examples=[]
    for example in c['examples']:
        if not any(match(row,example,c) for row in allrows):
            raise ValueError('Empty shortcut: '+example['label'])
        search={k:example[k] for k in ('q','group','facet','region') if example.get(k)}
        examples.append(link('?'+urlencode(search)+'#matches',example['label']))
    body=body.replace('{{EXAMPLES}}',''.join(examples))
    body=body.replace('<!-- extra-control -->', '<label>'+esc(c['columns'][c['extraFacet']])+'<select id="extra"></select></label>' if 'extraFacet' in c else '')
    body=body.replace('<!-- distance-control -->', (web/'distance.html').read_text() if (web/'distance.html').is_file() else '')
    render('',c['searchTitle'],c['description'],body)
    for name in ['page.html','search.html']:(dist/name).unlink()
    xml=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for path in sorted(paths):ET.SubElement(ET.SubElement(xml,'url'),'loc').text=base+path
    ET.ElementTree(xml).write(dist/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    (dist/'.nojekyll').touch()

if __name__=='__main__':build()
