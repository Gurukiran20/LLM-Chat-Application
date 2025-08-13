# app/services/chat_service.py

# UPDATED: Import the new GeminiClient instead of MistralClient
from app.integrations.gemini_api import GeminiClient  # Ensure this path is correct; adjust if needed, e.g.:
# from app.integrations.gemini import GeminiClient
# or
# from integrations.gemini_api import GeminiClient
from app.core.config.db import chat_collection
from datetime import datetime
# Note: bson.ObjectId is not used in this specific function but is often needed for DB operations.
# from bson import ObjectId 

class ChatService:
    def __init__(self):
        # UPDATED: Initialize GeminiClient
        self.gemini = GeminiClient(model_name="gemini-1.5-flash-latest") # Or "gemini-1.5-flash-latest" for speed

    async def generate_response(
        self,
        chat_history: list,
        user_input: str,
        user_id: str = "anonymous",
        chat_id: str = None
    ) -> str:
        # 1. Append the new user message to the history for context
        # This part remains the same.
        chat_history.append({"role": "user", "content": user_input})

        # 2. UPDATED: Get the model's response from the GeminiClient
        response = await self.gemini.send_message(chat_history)

        # 3. Append the assistant's response to the history for the next turn
        # This part remains the same.
        # We use "assistant" here as our internal standard role.
        # The GeminiClient will handle converting it to "model" for the API call.
        chat_history.append({"role": "assistant", "content": response})

        # 4. Save the user's message to the database
        # This part remains the same.
        chat_collection.insert_one({
            "user_id": user_id,
            "chat_id": chat_id,
            "role": "user",
            "content": user_input,
            "timestamp": datetime.utcnow()
        })

        # 5. Save the AI's response to the database
        # This part remains the same.
        chat_collection.insert_one({
            "user_id": user_id,
            "chat_id": chat_id,
            "role": "assistant", # Storing as "assistant" in DB is fine
            "content": response,
            "timestamp": datetime.utcnow()
        })

        return response