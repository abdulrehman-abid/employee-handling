import mysql.connector
import time
from mysql.connector.errors import DatabaseError
import os

"""===================== Database ======================="""

def get_connection():
    for i in range(15):  # retry 15 times
        try:
            return mysql.connector.connect(
                host="localhost",
                user=os.getenv("DB_USER", "root"),
                password="IsSQLiS2026",
                database=os.getenv("DB_NAME", "employees"),
                port=3306,
            )
        except Exception as e:
            print(f"DB not ready, retrying... {i+1}/15 - {e}")
            time.sleep(3)
    raise Exception("Could not connect to DB")


from contextlib import contextmanager
from typing import Iterator


@contextmanager
def get_cursor(commit=False):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        yield cursor
        if commit:
            conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()


"""===================== Create Tables ======================="""


def create_tables():
    with get_cursor(commit=True) as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(50) NOT NULL,
                cnic VARCHAR(15) NOT NULL,
                work_date DATE NOT NULL,
                hours_worked INT NOT NULL DEFAULT 0
            )
        """)


def init_db():
    retries = 5
    while retries > 0:
        try:
            create_tables()
            print("Database tables created/verified successfully!")
            return
        except DatabaseError as e:
            retries -= 1
            print(
                f"Database not ready yet ({e}). Retrying in 2 seconds... ({retries} attempts left)"
            )
            time.sleep(2)
    print("Could not connect to database during startup.")


# Run initialization safely
