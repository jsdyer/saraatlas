import json
from pathlib import Path
import sys
import tempfile
import unittest
from collections import Counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from assessments import extract, scope
import populations
from comparisons import matches, wider_terms
from build import build


class ScientificComparisons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        cls.rows = json.loads((ROOT/'web/data/assessments.json').read_text())

    def test_scope_is_not_inferred_from_missing_population(self):
        extinct = [r for r in self.rows if r['status']=='Extinct']
        self.assertEqual(Counter(r['scope'] for r in extinct),
                         {'Species':6, 'Named population':10, 'Subspecies or local form':9})
        self.assertIn('Great Auk',[r['name'] for r in extinct if r['scope']=='Species'])
        self.assertNotIn('Grizzly Bear',[r['name'] for r in extinct if r['scope']=='Species'])
        with self.assertRaises(ValueError):
            scope('Unreviewed', '', 'Extinct')

    def test_flycatchers_have_separate_assessments(self):
        birds = [r for r in self.rows if matches(r,{'q':'Flycatcher'})]
        self.assertEqual([(r['name'],r['status']) for r in birds], [
            ('Acadian Flycatcher','Endangered'),('Grey Flycatcher','Not at Risk'),
            ('Olive-sided Flycatcher','Special Concern')])
        self.assertEqual(birds[1]['date'],'April 1992')
        self.assertFalse(birds[1]['latin'])
        self.assertTrue(matches(birds[1],{'q':'Columbia Grey','kind':'Birds'}))
        self.assertEqual(wider_terms(birds,[['Acadian Flycatcher'],['New Example']]),
                         {'Acadian Flycatcher':'Flycatcher'})

    def test_all_guides_linked_and_static(self):
        root=ROOT/'dist'
        for slug in ['assessments']+[g['slug'] for g in json.loads((ROOT/'web/comparisons.json').read_text())]:
            url='https://coolcode.ca/saraatlas/results/'+slug+'/'
            page=(root/'results'/slug/'index.html').read_text()
            self.assertIn('rel="canonical" href="'+url+'"',page)
            self.assertIn(url,(root/'sitemap.xml').read_text())
            self.assertIn(url,(root/'results/index.html').read_text())
            self.assertIn('class="wildlife"',page)
            self.assertNotIn('{{',page)
        self.assertEqual(len(self.rows),1151)

    def test_population_groups_and_new_names(self):
        named=populations.groups(self.rows)
        self.assertEqual(len(named),93)
        self.assertEqual(sum(map(len,named.values())),321)
        self.assertEqual(sum(len({r['status'] for r in rows})>1 for rows in named.values()),68)
        self.assertEqual(len(named['Killer Whale']),5)
        extra=[dict(r,name='New Example') for r in named['Grizzly Bear']]
        added=populations.groups(extra+[dict(extra[0],population='')])
        self.assertEqual(added['New Example'],extra)
        with self.assertRaises(ValueError):
            populations.groups(extra+extra)
        path=ROOT/'dist/results/populations/index.html'
        page=path.read_text()
        self.assertIn('68</b> have more than one',page)
        self.assertIn('leaf.svg',page)
        self.assertIn('/results/populations/',(ROOT/'dist/sitemap.xml').read_text())

    def test_source_caption_and_complete_edition_required(self):
        headers=['Common name','Scientific name','Population name','Taxon','Range of occurrence','Assessment date']
        row=['Example, New','Example, New','Not applicable','Birds','ON, BC','April 2020']
        cells=lambda values:'<tr>'+''.join('<td>'+x+'</td>' for x in values)+'</tr>'
        html='<table><caption>Table&nbsp;8. Not at Risk</caption>'+cells(headers)+cells(row)+'</table>'
        with tempfile.TemporaryDirectory() as folder, patch('assessments.TABLES',{'8':('Not at Risk',1)}):
            path=Path(folder)/'test.html'
            path.write_text(html)
            self.assertEqual(extract(path)[0]['name'],'New Example')
            self.assertEqual(extract(path)[0]['places'],'Ontario, British Columbia')
            for bad in (html.replace('Risk','Other'),html+html,html.replace(cells(row),''),'<table></table>'):
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    extract(path)
