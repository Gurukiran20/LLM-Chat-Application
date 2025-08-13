import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    MONGODB_URI: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    DB_NAME: str = "chatgpt_clone"
    MISTRAL_API_KEY: str = os.getenv("MISTRAL_API_KEY", "2KUjTl2byoKNjgnyCk4UIKop6zE6wFFs")

settings = Settings()
