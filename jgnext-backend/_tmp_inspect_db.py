import sqlite3, os
db_path = r'c:\Projeto JGNEXT In\jgnext-backend\ai_credits.db'
if not os.path.exists(db_path):
    print('DB not found:', db_path)
else:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    try:
        cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cur.fetchall()
        print('Tables:', tables)
        if ('api_credentials',) in tables or any('api_cred' in t[0] for t in tables):
            cur.execute('SELECT id, service, label, api_key, extra FROM api_credentials')
            rows = cur.fetchall()
            for r in rows:
                print('ID:', r[0], 'SERVICE:', r[1], 'LABEL:', r[2], 'API_KEY:', (r[3][:6] + '...' if r[3] else None), 'EXTRA:', r[4])
        else:
            print('No api_credentials table, listing first 5 rows from any table:')
            for t in tables:
                try:
                    cur.execute(f"SELECT * FROM {t[0]} LIMIT 5")
                    print('---', t[0], cur.fetchall())
                except Exception as e:
                    print('Could not read table', t[0], e)
    except Exception as e:
        print('Error reading DB:', e)
    finally:
        conn.close()
