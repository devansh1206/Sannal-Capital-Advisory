import sqlite3
import os
DB='db.sqlite3'
if not os.path.exists(DB):
    print('NO_DB')
    raise SystemExit(1)
conn=sqlite3.connect(DB)
cur=conn.cursor()
try:
    cur.execute("SELECT id,email,is_superuser,is_staff,is_active FROM core_customuser WHERE is_superuser=1")
    rows=cur.fetchall()
    if not rows:
        print('NO_SUPERUSERS')
    else:
        for r in rows:
            print(r)
finally:
    conn.close()
