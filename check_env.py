import os
from dotenv import load_dotenv

load_dotenv()
print('User:', os.getenv('PGUSER'))
print('Host:', os.getenv('PGHOST'))
print('Port:', os.getenv('PGPORT'))
print('Database:', os.getenv('PGDATABASE'))
print('Password set:', bool(os.getenv('PGPASSWORD')))