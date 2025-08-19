import sqlite3, json, sys
db='ai_credits.db'
try:
    conn=sqlite3.connect(db)
    cur=conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables=cur.fetchall()
    out={'tables':[t[0] for t in tables]}
    for t in out['tables']:
        cur.execute(f"PRAGMA table_info({t})")
        cols=cur.fetchall()
        cur.execute(f"SELECT * FROM {t} LIMIT 50")
        rows=cur.fetchall()
        out[t]={'cols':cols,'rows':rows}
    print(json.dumps(out, default=str, indent=2, ensure_ascii=False))
except Exception as e:
    print('ERROR',e)
    sys.exit(1)
