from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

mongo_url = os.getenv("MONGO_URL")
db_name = os.getenv("DB_NAME")

try:
    client = MongoClient(mongo_url, serverSelectionTimeoutMS=5000)

    client.server_info()   # force connection test

    db = client[db_name]

    predictions_collection = db["predictions"]
    users_collection = db["users"]

    print("✅ MongoDB Connected Successfully")

except Exception as e:
    print("❌ MongoDB Connection Failed:", e)