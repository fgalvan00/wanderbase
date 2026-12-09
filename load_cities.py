import csv
from db import get_connection

INSERT = """
INSERT INTO cities (name, country_code, latitude, longitude)
VALUES (%s, %s, %s, %s)
ON CONFLICT (name, country_code) DO NOTHING
"""


def main():
    with open('data/cities.csv', newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    with get_connection() as conn:
        for r in rows:
            conn.execute(INSERT, (
                r['city'], r['country_code'],
                float(r['latitude']), float(r['longitude']),
            ))
    print(f'{len(rows)} rows processed')


if __name__ == '__main__':
    main()