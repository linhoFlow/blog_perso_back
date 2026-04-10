from pymongo import MongoClient
from app.config import Config
import sys

class Database:
    _instance = None
    client = None
    db = None

    @classmethod
    def initialize(cls):
        if cls._instance is None:
            try:
                cls.client = MongoClient(Config.MONGODB_URI)
                # Test connection
                cls.client.admin.command('ping')
                # Extract DB name from URI or default
                db_name = Config.MONGODB_URI.split('/')[-1].split('?')[0]
                cls.db = cls.client[db_name]
                cls._instance = cls
                print(f"Connexion établie avec MongoDB")
            except Exception as e:
                print(f"Erreur lors de la connexion à la base de données : {str(e)}")
                sys.exit(1)
        return cls._instance

    @classmethod
    def get_db(cls):
        if cls._instance is None:
            cls.initialize()
        return cls.db

# Global access helper
def get_db():
    return Database.get_db()
