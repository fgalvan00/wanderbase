import pandas as pd
from db import get_connection
INSERT = """
INSERT INTO cities (name, country_code, latitude, longitude)
VALUES (%s, %s, %s, %s)
ON CONFLICT (name, country_code) DO NOTHING
"""
def main():
    df = pd.read_csv('data/cities.csv')
    with get_connection() as conn:
        for row in df.itertuples():
            conn.execute(INSERT, (
                row.city, row.country_code, float(row.latitude), float(row.longitude)
            ))
        print(f'{len(df)} rows processed')
if __name__ == '__main__':
    main()