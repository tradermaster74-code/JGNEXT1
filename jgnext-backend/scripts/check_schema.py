from src.models.db import engine
import sqlite3

url = engine.url
print('Engine URL:', url)

conn = sqlite3.connect('jgnext.db')
cur = conn.cursor()
cur.execute("PRAGMA table_info('users')")
cols = cur.fetchall()
print('users table columns:')
for c in cols:
    print(c)
conn.close()
