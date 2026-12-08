import os
import time

import requests
from dotenv import load_dotenv

from db import get_connection

load_dotenv()

CODES = ['GB', 'IE', 'FR', 'ES', 'PT', 'IT', 'DE', 'NL', 'BE', 'LU',
         'CH', 'AT', 'DK', 'NO', 'SE', 'IS', 'MC', 'US', 'CA', 'MX']
BASE_URL = 'https://api.restcountries.com/countries/v5/codes.alpha_2'
FIELDS = ('names.common,codes.alpha_2,region,subregion,'
          'capitals,currencies,languages,population')

UPSERT = """
INSERT INTO countries
    (country_code, name, region, subregion, capital, currency, languages, population)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (country_code) DO UPDATE SET
    name = EXCLUDED.name, region = EXCLUDED.region, subregion = EXCLUDED.subregion,
    capital = EXCLUDED.capital, currency = EXCLUDED.currency,
    languages = EXCLUDED.languages, population = EXCLUDED.population
"""


def join_field(items, key):
    """Turn a list of objects into 'a, b' text using one key."""
    if not items:
        return None
    return ', '.join(i[key] for i in items if i.get(key))


def fetch_country(code, api_key):
    resp = requests.get(
        f'{BASE_URL}/{code}',
        params={'response_fields': FIELDS},
        headers={'Authorization': f'Bearer {api_key}'},
        timeout=30,
    )
    if not resp.ok:
        raise SystemExit(f'{code}: HTTP {resp.status_code} {resp.text[:300]}')
    objects = resp.json()['data']['objects']
    return objects[0] if objects else None


def main():
    api_key = os.getenv('RESTCOUNTRIES_API_KEY')
    if not api_key:
        raise SystemExit('Add RESTCOUNTRIES_API_KEY to your .env file')
    with get_connection() as conn:
        for code in CODES:
            c = fetch_country(code, api_key)
            if c is None:
                print('No data for', code)
                continue
            capitals = c.get('capitals') or []
            conn.execute(UPSERT, (
                c['codes']['alpha_2'], c['names']['common'],
                c.get('region'), c.get('subregion'),
                capitals[0].get('name') if capitals else None,
                join_field(c.get('currencies'), 'code'),
                join_field(c.get('languages'), 'name'),
                c.get('population'),
            ))
            conn.commit()
            print('Saved', code)
            time.sleep(0.6)


if __name__ == '__main__':
    main()