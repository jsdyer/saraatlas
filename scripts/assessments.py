"""Keep all seven scientific assessment categories separate from Schedule 1."""
import re
from occurrence_ranges import REGIONS, Tables

# COSEWIC May 2025, tables 6–9. Check this named edition against its totals.
TABLES = {
    '6': ('Extinct', 25), '7a': ('Extirpated', 22), '7b': ('Endangered', 378),
    '7c': ('Threatened', 201), '7d': ('Special Concern', 263),
    '8': ('Not at Risk', 200), '9': ('Data Deficient', 62),
}

# Editorial reading of table 6. A blank population column alone is insufficient.
# Stickleback pairs share a species name. Preserve the forms the committee assessed.
SPECIES = {'Sea Mink', 'Great Auk', 'Labrador Duck', 'Passenger Pigeon',
           'Deepwater Cisco', "Macoun\'s Shining Moss"}
FORMS = {'Caribou dawsoni subspecies', 'Banff Longnose Dace', 'Lake Ontario Kiyi',
         'Blue Walleye', 'Eelgrass Limpet',
         'Enos Lake Benthic Threespine Stickleback', 'Enos Lake Limnetic Threespine Stickleback',
         'Hadley Lake Benthic Threespine Stickleback', 'Hadley Lake Limnetic Threespine Stickleback'}


def scope(name, population, status):
    if population:
        return 'Named population'
    if status != 'Extinct':
        return 'No separate population named'
    if name in SPECIES:
        return 'Species'
    if name in FORMS:
        return 'Subspecies or local form'
    raise ValueError('Review scope of extinct assessment: ' + name)


def extract(path):
    parser = Tables()
    parser.feed(path.read_text(encoding='utf-8-sig'))
    parser.close()
    seen, rows = set(), []
    for caption, table in zip(parser.captions, parser.tables, strict=True):
        match = re.match(r'Table (\d+[a-z]?)\.', caption)
        if not match or match[1] not in TABLES:
            continue
        key = match[1]
        status, count = TABLES[key]
        if key in seen or len(table) != count + 1 or status.lower() not in caption.lower():
            raise ValueError('Review COSEWIC table ' + key)
        seen.add(key)
        area = 'Historical range of occurrence' if status in ('Extinct', 'Extirpated') else 'Range of occurrence'
        for values in table[1:]:
            item = dict(zip(table[0], values, strict=True))
            name = ' '.join(reversed(item['Common name'].split(', ', 1)))
            pop = item['Population name']
            pop = '' if pop == 'Not applicable' else pop
            # Table 8 duplicates the common name in its scientific-name column.
            latin = item['Scientific name']
            if latin == item['Common name']:
                latin = ''
            places = ', '.join(REGIONS[k.strip()] for k in item[area].split(','))
            date = item['Assessment date']
            lost = item.get('Extinction date', item.get('Extirpation date', ''))
            if not (name and item['Taxon'] and date and places):
                raise ValueError('Incomplete assessment in table ' + key)
            rows.append(dict(name=name, status=status, population=pop, kind=item['Taxon'],
                             scope=scope(name, pop, status), latin=latin, places=places,
                             date=date, lost='' if lost == 'Not applicable' else lost))
    if seen != set(TABLES) or len({(r['name'], r['population'], r['latin']) for r in rows}) != len(rows):
        raise ValueError('Missing assessment table or duplicate entry')
    return sorted(rows, key=lambda r: (r['name'], r['population']))
