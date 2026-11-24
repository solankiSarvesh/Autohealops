import os
import json
import sqlite3
from pymongo import MongoClient

try:
    import dns.resolver
    dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
    dns.resolver.default_resolver.nameservers = ['8.8.8.8', '1.1.1.1', '8.8.4.4']
except Exception:
    pass

CONFIG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'knowledge', 'mongo_config.json'))

def get_mongo_uri() -> str:
    uri = os.getenv("MONGO_URI")
    if not uri and os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r") as f:
                data = json.load(f)
                uri = data.get("mongo_uri")
        except Exception:
            pass
    return uri or "mongodb://localhost:27017/autohealops"

_client = None

def get_client() -> MongoClient:
    global _client
    if _client is None:
        uri = get_mongo_uri()
        _client = MongoClient(
            uri,
            serverSelectionTimeoutMS=30000,
            connectTimeoutMS=30000,
            socketTimeoutMS=30000,
            maxPoolSize=50
        )
    return _client

def get_database():
    client = get_client()
    db_name = os.getenv("MONGO_DB_NAME", "autohealops")
    return client[db_name]

def get_collection(name: str):
    db = get_database()
    return db[name]

def init_db():
    db = get_database()
    # 1. Setup Indexes
    try:
        db.users.create_index("email", unique=True)
        db.incidents.create_index("id", unique=True)
        db.incidents.create_index([("timestamp", -1)])
        print("[MongoDB] Indexes verified.")
    except Exception as e:
        print(f"[MongoDB] Index setup note: {e}")

    # 2. Automated Migration from SQLite (if autohealops.db exists)
    sqlite_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'knowledge', 'autohealops.db'))
    if os.path.exists(sqlite_path):
        try:
            conn = sqlite3.connect(sqlite_path)
            conn.row_factory = sqlite3.Row
            c = conn.cursor()

            # Migrate Users
            c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
            if c.fetchone():
                c.execute("SELECT * FROM users")
                for u in c.fetchall():
                    user_doc = {
                        "email": u["email"],
                        "password": u["password"],
                        "github_username": u["github_username"] or ""
                    }
                    db.users.update_one({"email": user_doc["email"]}, {"$set": user_doc}, upsert=True)

            # Migrate Incidents
            c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='incidents'")
            if c.fetchone():
                c.execute("SELECT * FROM incidents")
                for inc in c.fetchall():
                    raw_diag = inc["diagnosis_json"]
                    diag_obj = {}
                    if raw_diag:
                        try:
                            diag_obj = json.loads(raw_diag)
                        except Exception:
                            diag_obj = {"raw": raw_diag}

                    incident_doc = {
                        "id": inc["id"],
                        "pod_name": inc["pod_name"],
                        "failure_reason": inc["failure_reason"],
                        "diagnosis": diag_obj,
                        "resolved": bool(inc["resolved"]),
                        "timestamp": inc["timestamp"]
                    }
                    db.incidents.update_one({"id": incident_doc["id"]}, {"$set": incident_doc}, upsert=True)

            conn.close()
            print("[MongoDB] Successfully migrated existing records from SQLite to MongoDB Atlas!")
        except Exception as e:
            print(f"[MongoDB] SQLite migration note: {e}")

if __name__ == "__main__":
    init_db()
    print("Database connected to:", get_mongo_uri()[:35] + "...")
