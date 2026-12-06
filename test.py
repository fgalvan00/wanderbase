import db

print('Loaded from:', db.__file__)
print('Functions:', [n for n in dir(db) if not n.startswith('_')])

from db import get_connection

with get_connection() as conn:
    print(conn.execute('SELECT 1 AS ok').fetchone())