from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api.routes import router as chat_router
from utcnow import datetime
from datetime import datetime, timezone
'''from dotenv import load_dotenv
load_dotenv()'''
from app.api.routes import router

# Correct usage
timestamp = datetime.now(timezone.utc)


app = FastAPI()

# Mount static folder html,css
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include route handlers from routes.py
#app.include_router(chat_router)
app.include_router(router)
