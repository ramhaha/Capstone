#!/usr/bin/env python3
import sys
import os
import psycopg2
import csv

if len(sys.argv) != 6 and len(sys.argv) != 7:
    print(len(sys.argv))
    print(f"Usage: {sys.argv[0]} <csv_file> <host> <user> <password> <dbname> <table_name>")
    sys.exit(1)

csv_file, host, user, password, dbname = sys.argv[1:6]
if sys.argv[6:]:
    table_name = sys.argv[6]
else:
    table_name = os.path.splitext(os.path.basename(csv_file))[0]

conn = psycopg2.connect(dbname=dbname, user=user, password=password, host=host)
cur = conn.cursor()

with open(csv_file, newline='') as f:
    reader = csv.reader(f)
    headers = next(reader)
    
    cleaned_headers = []
    for i, h in enumerate(headers):
        if h.strip():
            cleaned_headers.append(h.strip())
        else:
            cleaned_headers.append(f"column_{i}")
    
    columns = ', '.join(f'"{h}" TEXT' for h in cleaned_headers)
    create_table = f'CREATE TABLE IF NOT EXISTS "{table_name}" ({columns});'
    cur.execute(create_table)
    conn.commit()

    placeholders = ', '.join(['%s'] * len(cleaned_headers))
    insert_sql = f'INSERT INTO "{table_name}" ({', '.join('"'+h+'"' for h in cleaned_headers)}) VALUES ({placeholders})'
    for row in reader:
        cur.execute(insert_sql, row)
    conn.commit()

cur.close()
conn.close()
print(f"Loaded {csv_file} into table {table_name}.")
