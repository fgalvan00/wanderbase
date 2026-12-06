import os
from pathlib import Path
import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row
load_dotenv()
def get_connection():
    return psycopg.connect(
        #OPENS CONNECTION TO APP DB
        host=os.getenv('PGHOST', 'localhost'),
        port=os.getenv('PGPORT', '5432'),
        user=os.getenv('PGPASSWORD'),
        row_factory=dict_row
    )
def run_sql_file(path):
    # RUNS SQL FILE
    with get_connection() as conn:
        conn.execute(Path(path).read_text(encoding=('utf-8')))