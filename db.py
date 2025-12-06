import psycopg2
from psycopg2 import OperationalError

DB_CONFIG = {
    'dbname': 'stokolos',
    'user': 'postgres',
    'password': 'qsx12355600',
    'host': 'localhost',
    'port': '5432'
}

def get_db_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except OperationalError as e:
        print(f"Ошибка подключения к БД: {e}")
        return None