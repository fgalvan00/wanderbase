import time

import requests

from db import get_connection

URL = 'https://archive-api.open-meteo.com/v1/archive'

INSERT = """
INSERT INTO climate_daily (city_id, day, temp_max_c, temp_min_c, precip_mm) VALUES (%s, %s, %s, %s, %s)
ON CONFLICT (city_id, day) DO NOTHING
"""


def fetch_daily(lat, lon):
    params = {
        'latitude': lat, 'longitude': lon,
        'start_date': '2015-01-01', 'end_date': '2024-12-31',
        'daily': 'temperature_2m_max,temperature_2m_min,precipitation_sum', 'timezone': 'auto',
    }
    resp = requests.get(URL, params=params, timeout=60)
    resp.raise_for_status()
    return resp.json()['daily']


def main():
    with get_connection() as conn:
        cities = conn.execute(
            'SELECT city_id, name, latitude, longitude FROM cities '
            'WHERE city_id NOT IN (SELECT DISTINCT city_id FROM climate_daily) '
            'ORDER BY city_id'
        ).fetchall()
        for c in cities:
            try:
                daily = fetch_daily(c['latitude'], c['longitude'])
            except requests.RequestException as err:
                print('Skipped', c['name'], err)
                continue
            rows = [
                (c['city_id'], day, hi, lo, rain) for day, hi, lo, rain in zip(
                    daily['time'], daily['temperature_2m_max'], daily['temperature_2m_min'], daily['precipitation_sum'])
            ]
            with conn.cursor() as cur:
                cur.executemany(INSERT, rows)
            conn.commit()
            print('Done', c['name'], len(rows), 'days')
            time.sleep(2)


if __name__ == '__main__':
    main()