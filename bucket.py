import argparse

from db import get_connection


def find_city(conn, name):
    row = conn.execute(
        'SELECT city_id FROM cities WHERE LOWER(name) = LOWER(%s)',
        (name,),
    ).fetchone()
    if row is None:
        raise SystemExit(f'City not found: {name}')
    return row['city_id']


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)

    add = sub.add_parser('add')
    add.add_argument('city')
    add.add_argument('--excitement', type=int, default=5)
    add.add_argument('--budget', type=float)
    add.add_argument('--notes')

    visit = sub.add_parser('visit')
    visit.add_argument('city')

    sub.add_parser('list')

    args = p.parse_args()

    with get_connection() as conn:
        if args.cmd == 'add':
            conn.execute(
                'INSERT INTO bucket_list (city_id, excitement, budget_usd, notes) '
                'VALUES (%s, %s, %s, %s)',
                (find_city(conn, args.city), args.excitement, args.budget, args.notes),
            )
        elif args.cmd == 'visit':
            conn.execute(
                "UPDATE bucket_list SET status = 'visited' WHERE city_id = %s",
                (find_city(conn, args.city),),
            )
        else:
            rows = conn.execute(
                'SELECT c.name, b.status, b.excitement, b.budget_usd '
                'FROM bucket_list b JOIN cities c USING (city_id) '
                'ORDER BY b.excitement DESC NULLS LAST'
            )
            for r in rows:
                print(r['name'], '|', r['status'], '|', r['excitement'], '|', r['budget_usd'])


if __name__ == '__main__':
    main()