from pymongo import MongoClient
from config import MONGODB_URI, MONGODB_DB

_client = None
_db = None

def connect_database():
    global _client, _db
    if _client is None:
        _client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        _client.admin.command("ping")
        _db = _client[MONGODB_DB]
        from database.collections import ensure_indexes
        ensure_indexes()
    return _db

def close_database():
    global _client, _db
    if _client is not None:
        _client.close()
        _client = None
        _db = None
