import requests
from db import get_connection
CODES = ['GB', 'IE', 'FR', 'ES', 'PT', 'IT', 'DE', 'NL', 'BE', 'LU',
         'CH', 'AT', 'DK', 'NO', 'SE', 'IS', 'MC', 'US', 'CA', 'MX']
URL = 'https://restcountries.com/v3.1/alpha'
FIELDS = 'cca2,name,region,subregion,capital,currencies,languages,population'
UPSERT = """
INSERT INTO countries
    (country_code, name, region, subregion, capital, currency, language, population)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT(country_code) DO UPDATE SET
    name = EXCLUDE.name, region = EXCLUDED.region, subregion = EXCLUDED.subregion,
    capital = EXCLUDED.capital, currency = EXCLUDED.currency, languages = EXCLUDED.languages, population = EXCLUDED.population
"""
def main():
    resp = requests.get(
        URL, params= {'codes': ','.join(CODES), 'fields': FIELDS}, timeout=30
    )
    print(resp.status_code, resp.text[:300])
    resp.raise_for_status()
    with get_connection() as conn:
        for c in resp.json():
            conn.execute(UPSERT, (
            c['cca2'], c['name']['common'], c.get('region'),
            c.get('subregion'), (c.get('capital') or [None])[0],
            ', '.join(c.get('currencies', {}).keys()),
            ', '.join(c.get('languages', {})),
            c.get('population'),
        ))
    print("Countries loaded")
if __name__ == '__main__':
    main()