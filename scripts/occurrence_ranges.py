"""Read species-level tables from COSEWIC's named national assessment edition."""
from collections import defaultdict
from html.parser import HTMLParser

REGIONS = dict(AB='Alberta', BC='British Columbia', MB='Manitoba', NB='New Brunswick',
               NL='Newfoundland and Labrador', NS='Nova Scotia', NT='Northwest Territories',
               NU='Nunavut', ON='Ontario', PE='Prince Edward Island', QC='Quebec',
               SK='Saskatchewan', YT='Yukon')
for ocean in ('Arctic Ocean', 'Atlantic Ocean', 'Pacific Ocean'):
    REGIONS[ocean] = ocean


class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.captions = []
        self.caption = None
        self.row = None
        self.cell = None
        self.table = None

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            self.table = []
            self.captions.append("")
        elif tag == "caption" and self.table is not None:
            self.caption = []
        elif tag == 'tr' and self.table is not None:
            self.row = []
        elif tag in ('td', 'th') and self.row is not None:
            self.cell = []

    def handle_data(self, text):
        if self.caption is not None:
            self.caption.append(text)
        if self.cell is not None:
            self.cell.append(text)

    def handle_endtag(self, tag):
        if tag == "caption" and self.caption is not None:
            self.captions[-1] = " ".join(" ".join(self.caption).split())
            self.caption = None
        elif tag in ('td', 'th') and self.cell is not None:
            self.row.append(' '.join(''.join(self.cell).split()))
            self.cell = None
        elif tag == 'tr' and self.row is not None:
            self.table.append(self.row)
            self.row = None
        elif tag == 'table' and self.table is not None:
            self.tables.append(self.table)
            self.table = None


def index_ranges(path, normalize):
    parser = Tables()
    parser.feed(path.read_text(encoding='utf-8-sig'))
    parser.close()
    index = defaultdict(list)
    for table in parser.tables:
        if not table or not {'Common name', 'Scientific name', 'Population name', 'Assessment date'} <= set(table[0]):
            continue
        heading = table[0]
        range_type = next((label for label in heading if label in ('Historical range of occurrence', 'Range of occurrence')), None)
        if not range_type:
            continue
        for cells in table[1:]:
            row = dict(zip(heading, cells))
            common = ' '.join(reversed(row['Common name'].split(', ', 1)))
            population = row['Population name']
            key = tuple(map(normalize, (common, row['Scientific name'], '' if population == 'Not applicable' else population)))
            names = [REGIONS[code.strip()] for code in row[range_type].split(',')]
            index[key].append((', '.join(names), range_type))
    if not index:
        raise ValueError('COSEWIC report has no named ranges')
    return index
