"""Collect only the unrestricted global category per exact Canadian binomial.

The token is available to one Actions step. Never persist an API response.
Keep citations so readers can inspect the original assessments at IUCN.
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'scripts/global-categories.json'
BASE = 'https://api.iucnredlist.org/api/v4/'
CATEGORIES = {
    'EX': 'Extinct', 'EW': 'Extinct in the Wild', 'CR': 'Critically Endangered',
    'EN': 'Endangered', 'VU': 'Vulnerable', 'NT': 'Near Threatened',
    'LC': 'Least Concern', 'DD': 'Data Deficient', 'NE': 'Not Evaluated',
}


def names(rows):
    return sorted({row['latin'] for row in rows
                   if row['population'] and re.fullmatch('[A-Z][a-z]+ [a-z]+', row['latin'])})


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(path):
    token = os.getenv('IUCN_REDLIST_TOKEN', '').strip()
    if not token:
        raise ValueError('Set IUCN_REDLIST_TOKEN in Actions.')
    headers = {'Authorization': token, 'Accept': 'application/json',
               'User-Agent': 'SARAAtlas/1.0 (https://coolcode.ca/saraatlas/)'}
    for attempt in range(3):
        try:
            with build_opener(NoRedirect()).open(Request(BASE + path, headers=headers), timeout=20) as result:
                return json.load(result)
        except HTTPError as e:
            if e.code == 404 and path.startswith('taxa/scientific_name?'):
                return None
            if e.code not in (502, 503, 504) or attempt == 2:
                raise RuntimeError(f'Red List returned HTTP {e.code}. Capture unchanged.') from None
        except (TimeoutError, URLError):
            if attempt == 2:
                raise RuntimeError('Red List timed out. Capture unchanged.') from None
        except (ValueError, UnicodeError):
            raise RuntimeError('Invalid Red List request or response. Capture unchanged.') from None
        time.sleep(5 * (attempt + 1))


def category(name, response):
    if response is None:
        return None
    taxon = response['taxon']
    if (taxon['scientific_name'] != name or taxon['species'] is not True or
            taxon.get('subpopulation_name') or taxon.get('infra_name')):
        return None
    matches = [a for a in response['assessments']
               if a['latest'] is True and a['taxon_scientific_name'] == name
               and str(a['sis_taxon_id']) == str(taxon['sis_id'])
               and any(str(s['code']) == '1' for s in a['scopes'])]
    if len(matches) != 1:
        return None
    entry = matches[0]
    code = entry['red_list_category_code']
    url = entry['url']
    if code not in CATEGORIES or not re.fullmatch(r'https://www\.iucnredlist\.org/species/\d+/\d+', url):
        raise ValueError('Unexpected Red List category or citation.')
    return {'category': code, 'citation': url}


def collect(rows, old, fetch=request, pause=time.sleep):
    version = fetch('information/red_list_version')['red_list_version']
    if not re.fullmatch(r'20\d\d-\d+', version):
        raise ValueError('Unexpected Red List version.')
    targets = names(rows)
    previous = old.get('categories', {})
    result = {}
    for name in targets:
        if old.get('version') == version and name in previous:
            result[name] = previous[name]
            continue
        pause(1.1)
        genus, species = name.split()
        query = urlencode({'genus_name': genus, 'species_name': species})
        result[name] = category(name, fetch('taxa/scientific_name?' + query))
    count = sum(map(bool, result.values()))
    if not targets or count < len(targets) / 2 or count < sum(map(bool, previous.values())) * .9:
        raise ValueError(f'Only {count} of {len(targets)} named species matched. Inspect upstream coverage.')
    print(f'Checked Red List {version}. Matched {count} of {len(targets)} Canadian scientific names.')
    return {'version': version, 'checked_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
            'categories': result}


if __name__ == '__main__':
    prior = json.loads(OUTPUT.read_bytes()) if OUTPUT.exists() else {}
    data = collect(json.loads((ROOT / 'web/data/assessments.json').read_bytes()), prior)
    OUTPUT.write_text(json.dumps(data, indent=2) + '\n')
