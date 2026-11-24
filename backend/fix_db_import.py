import sys

with open('app/api/main.py', 'r') as f:
    c = f.read()

c = c.replace("from app.database import get_db", "from app.db.database import get_db")

with open('app/api/main.py', 'w') as f:
    f.write(c)
