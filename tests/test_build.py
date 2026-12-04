import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build import ROOT,build,match

class PublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):build()

    def test_real_examples_are_canonical_and_linked(self):
        cfg=json.loads((ROOT/'web/config.json').read_text())
        urls=[n.text for n in ET.parse(ROOT/'dist/sitemap.xml').findall('./{*}url/{*}loc')]
        base='https://coolcode.ca/'+cfg['id']+'/'
        for page in cfg['pages']:
            path='results/'+page['slug']+'/'
            self.assertIn(base+path,urls)
            html=(ROOT/'dist'/path/'index.html').read_text()
            self.assertIn('rel="canonical" href="'+base+path+'"',html)
            self.assertIn('<tbody><tr>',html)
            self.assertIn(base+path,(ROOT/'dist/index.html').read_text())
        self.assertFalse('{{' in (ROOT/'dist/index.html').read_text())

    def test_shards_cover_the_capture_and_are_nonempty(self):
        data=ROOT/'web/data'; index=json.loads((data/'index.json').read_text())
        self.assertEqual(index['count'],sum(g['count'] for g in index['groups']))
        for group in index['groups']:
            rows=json.loads((data/group['file']).read_text())
            self.assertTrue(rows)
            self.assertTrue(all(row[1]==group['label'] for row in rows))

    def test_region_requires_an_assessed_range_for_the_exact_population(self):
        data = ROOT/'web/data'
        cfg = json.loads((ROOT/'web/config.json').read_text())
        groups = json.loads((data/'index.json').read_text())['groups']
        rows = [r for g in groups for r in json.loads((data/g['file']).read_text())]
        salmon = next(r for r in rows if r[0] == 'Atlantic Salmon' and r[4] == 'Inner Bay of Fundy population')
        self.assertTrue(match(salmon, {'region':'Nova Scotia'}, cfg))
        self.assertFalse(match(salmon, {'region':'British Columbia'}, cfg))
        ferret = next(r for r in rows if r[0] == 'Black-footed Ferret')
        self.assertEqual(ferret[9], 'Historical range of occurrence')
        self.assertFalse(match(ferret, {'region':'Alberta'}, cfg))
        self.assertFalse(match(salmon[:8], {'region':'Nova Scotia'}, cfg))

    def test_region_chart_is_canonical_and_counts_only_matching_ranges(self):
        from regions import chart
        base = 'https://coolcode.ca/saraatlas/results/regions/'
        self.assertIn(base, (ROOT/'dist/sitemap.xml').read_text())
        self.assertIn('rel="canonical" href="'+base+'"', (ROOT/'dist/results/regions/index.html').read_text())
        rows = [['Example','Endangered','Birds','','','','','','Alpha, Beta','Range of occurrence'],
                ['Other','Endangered','Birds','','','','','','Gamma','Historical range of occurrence']]
        html = chart(rows, {'meanings':{'Endangered':'Example'}}, {'period':'Sample'})
        self.assertIn('place="Alpha"',html)
        self.assertIn('place="Beta"',html)
        self.assertNotIn('Gamma',html)
        self.assertIn('place 1 of 2',html)
