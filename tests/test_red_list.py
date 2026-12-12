import sys
from pathlib import Path
from unittest import TestCase
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from red_list import names, collect, category


class GlobalMatches(TestCase):
    def setUp(self):
        self.name = 'Example species'
        self.rows = [{'latin': self.name, 'population': 'East'}]
        self.entry = {'taxon_scientific_name': self.name, 'sis_taxon_id': 4,
                      'latest': True, 'red_list_category_code': 'VU', 'scopes': [{'code': '1'}],
                      'url': 'https://www.iucnredlist.org/species/4/123', 'ignore': 'exclude'}
        self.data = {'taxon': {'scientific_name': self.name, 'species': True, 'sis_id': 4},
                     'assessments': [self.entry]}

    def test_exclude_subspecies_missing_populations_and_duplicate_names(self):
        self.assertEqual(names(self.rows * 2 + [{'latin': 'Other species', 'population': ''},
                                                {'latin': 'Example species nova', 'population': 'South'}]), [self.name])

    def test_reject_regional_old_different_or_ambiguous(self):
        for change in [{'scopes': [{'code': '2'}]}, {'latest': False},
                       {'taxon_scientific_name': 'Example another'}, {'sis_taxon_id': 9}]:
            self.assertIsNone(category(self.name, dict(self.data, assessments=[dict(self.entry, **change)])))
        self.assertIsNone(category(self.name, dict(self.data, assessments=[self.entry] * 2)))
        self.assertIsNone(category(self.name, None))
        self.assertEqual(category(self.name, self.data), {'category': 'VU', 'citation': self.entry['url']})
        self.entry['url'] = 'https://other.example/species/4/123'
        with self.assertRaises(ValueError):
            category(self.name, self.data)

    def test_only_refresh_new_names_or_changed_edition(self):
        calls = []
        def fetch(path):
            calls.append(path)
            return {'red_list_version': '2026-1'} if path.startswith('information/') else self.data
        data = collect(self.rows, {}, fetch, lambda _: None)
        self.assertEqual(len(calls), 2)
        calls.clear()
        data = collect(self.rows, data, fetch)
        self.assertEqual(calls, ['information/red_list_version'])
        data['version'] = '2025-2'
        self.assertEqual(collect(self.rows, data, fetch, lambda _: None)['version'], '2026-1')
        self.assertEqual(len(calls), 3)
        with self.assertRaises(ValueError):
            collect(self.rows, {}, lambda p: fetch(p) if p.startswith('information') else None, lambda _: None)
