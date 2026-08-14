from db import get_db

db = get_db()
cur = db.cursor()
cur.execute("SELECT * FROM skills")
rows = cur.fetchall()
print(f"Total skills: {len(rows)}")
for r in rows:
    print(r)
cur.close()
db.close()
