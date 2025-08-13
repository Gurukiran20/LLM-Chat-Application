from pymongo import MongoClient
from app.core.config.settings import settings

client = MongoClient(settings.MONGODB_URI)
db = client[settings.DB_NAME]
chat_collection = db["chat_collection"]
