# setup_db.py – creates the database, the tables and the test data with one command: python setup_db.py
# It runs database/schema.sql (the tables) and then database/seed.sql (the demo data).

import os
import sys

import pymysql
from pymysql.constants import CLIENT

import config

DATABASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "database")  # backend/../database


def run_file(connection, file_name):     # runs every SQL command of one .sql file
    with open(os.path.join(DATABASE_DIR, file_name), encoding="utf-8") as f:
        sql = f.read()
    with connection.cursor() as cursor:
        cursor.execute(sql)              # MULTI_STATEMENTS lets one call run many SQL commands
        while cursor.nextset():          # reads the result of each command until the last one
            pass
    print(f"  OK {file_name} executed")


def main():
    print("Setting up the OpportuNest database...")
    settings = {k: v for k, v in config.DB.items() if k != "database"}  # the database does not exist yet
    connection = pymysql.connect(**settings, charset="utf8mb4", autocommit=True, client_flag=CLIENT.MULTI_STATEMENTS)
    try:
        run_file(connection, "schema.sql")  # 1. creates the database and the 9 tables
        run_file(connection, "seed.sql")    # 2. inserts the test users and opportunities
        print("Done! Now run: python app.py")
    finally:
        connection.close()


if __name__ == "__main__":
    try:
        main()
    except pymysql.err.OperationalError as err:
        print("\nSetup failed:", err)
        print("Check that MySQL is started (green) in the XAMPP Control Panel.")
        sys.exit(1)
