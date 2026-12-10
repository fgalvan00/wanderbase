import time
import requests
from db import get_connection
URL = 'https://archive-api.open-meteo.com/v1/archive'
INERT = """
INERT INTO climate_daily (city_id, day, temp_max_c, temp_min_c, percip_mm)
"""
VALUES()