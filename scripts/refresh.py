"""Read only Schedule 1 and attach individually matched COSEWIC assessments."""
from collections import defaultdict
import re
import unicodedata
from xml.etree import ElementTree
from store_data import publish, table, dump
from assessments import extract
from occurrence_ranges import index_ranges

def norm(value):
    return ' '.join(re.findall(r'[a-z0-9]+',unicodedata.normalize('NFKD',value.casefold()).encode('ascii','ignore').decode()))

def collect(source, config, stage):
    law=ElementTree.parse(source.get('sara.xml',config['inputs']['law'])).getroot()
    schedule=next(s for s in law.findall('.//Schedule') if s.findtext('ScheduleFormHeading/Label')=='SCHEDULE 1')
    assessments=defaultdict(list)
    with table(source.get('risk-assess.csv',config['inputs']['assessments']),encoding='cp1252') as reader:
        for r in reader:
            assessments[norm(r['scientific_name'])].append(r)
    report = source.get('cosewic2025.html', config['inputs']['ranges'])
    ranges = index_ranges(report, norm)
    dump(stage / 'assessments.json', extract(report))
    rows=[]
    for part in schedule.findall('DocumentInternal/Group'):
        status=part.findtext('GroupHeading/TitleText').removesuffix(' Species')
        for section in part.findall('.//BilingualGroup'):
            taxon=section.findtext('TitleText')
            for node in section.findall('BilingualItemEn'):
                full=' '.join(''.join(node.itertext()).split())
                match=re.search(r'\(([^()]+)\)',full)
                if not match: raise ValueError('Unrecognized legal entry '+full)
                common=full[:match.start()].strip(); latin=match[1]; population=full[match.end():].strip(' ,')
                parts=common.split(', ',1)
                name=' '.join(reversed(parts)) if len(parts)==2 else common
                candidates=assessments[norm(latin)]
                exact=[a for a in candidates if norm(a['common_name'])==norm(name+' '+population)]
                ref=exact[0] if len(exact)==1 else None
                matches = ranges.get((norm(name), norm(latin), norm(population)), [])
                range_name, range_type = matches[0] if len(matches) == 1 else ('', '')
                rows.append([name,status,taxon,latin,population or 'Whole listed entry',ref['cosewic_status'] if ref else '',ref['cosewic_date'].replace('/','-') if ref else '',section.findtext('TitleText'), range_name, range_type])
    if not any(r[8] for r in rows): raise ValueError('No legal entries matched an assessment range')
    if len(set(r[1] for r in rows))!=4: raise ValueError('Expected four legal status groups')
    return sorted(rows), 'Justice Laws consolidation current to '+law.attrib['{http://justice.gc.ca/lims}current-date']

if __name__=='__main__': publish(collect)
