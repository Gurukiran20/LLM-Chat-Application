import os
import asyncio
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from a .env file
load_dotenv()

class GeminiClient:
    def __init__(self, model_name="gemini-1.5-flash-latest"):
        """
        Initializes the Gemini client.
        
        Args:
            model_name (str): The name of the Gemini model to use.
                              e.g., "gemini-1.5-pro-latest" or "gemini-1.5-flash-latest".
        """
        # 1. Get API key from environment variables
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY is missing from your environment.")
        
        # 2. Configure the Gemini library with the API key
        genai.configure(api_key=self.api_key)
        
        # 3. Initialize the specific generative model
        self.model = genai.GenerativeModel(model_name)

    def _convert_chat_history(self, chat_history: list) -> list:
        """
        Converts a chat history from a generic format to Gemini's format.
        - Changes the role 'assistant' to 'model'.
        - Wraps content in a 'parts' list.
        """
        gemini_history = []
        for message in chat_history:
            role = "model" if message["role"] == "assistant" else message["role"]
            gemini_history.append({
                "role": role,
                "parts": [message["content"]]
            })
        return gemini_history

    async def send_message(self, chat_history: list) -> str:
        """
        Sends the chat history to the Gemini API and gets a response.
        
        Args:
            chat_history (list): A list of message dictionaries, e.g.,
                                 [{"role": "user", "content": "Hello"}]
                                 
        Returns:
            str: The text response from the model.
        """
        # Convert history to the format Gemini expects
        converted_history = self._convert_chat_history(chat_history)
        
        # Start a chat session from the history
        chat_session = self.model.start_chat(history=converted_history[:-1])
        
        # Get the last user message to send
        last_user_message = converted_history[-1]["parts"][0]

        try:
            # 4. Use the library's async method to generate content
            response = await chat_session.send_message_async(last_user_message)
            return response.text
        except Exception as e:
            # 5. Handle potential API errors
            print(f"Gemini API Error: {e}")
            return "Sorry, something went wrong with the Gemini API."

# --- Example Usage ---
async def main():
    try:
        # Initialize the client
        gemini_client = GeminiClient(model_name="gemini-1.5-flash-latest") # Using flash for speed

        # Create a sample chat history (can be multi-turn)
        history = [
            {"role": "user", "content": "Explain the concept of 'prompt engineering' in one sentence."},
            {"role": "assistant", "content": "Prompt engineering is the art of designing effective inputs to guide an AI model toward a desired output."},
            {"role": "user", "content": "Why is it important?"}
        ]

        print(f"User: {history[-1]['content']}")
        
        # Send the message and get a response
        ai_response = await gemini_client.send_message(history)
        
        print(f"Gemini: {ai_response}")

    except ValueError as e:
        print(e)

if __name__ == "__main__":
    asyncio.run(main())