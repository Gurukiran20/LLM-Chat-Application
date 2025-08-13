'''import requests

API_URL = "https://api.mistral.ai/v1/chat/completions"
API_KEY = "your_mistral_api_key_here"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

data = {
    "model": "mistral-small",  # or mistral-medium / mistral-large
    "messages": [
        {"role": "user", "content": "Hello, how are you?"}
    ]
}

response = requests.post(API_URL, headers=headers, json=data)

print(response.json())
import requests

API_URL = "https://api.mistral.ai/v1/chat/completions"
API_KEY = "2KUjTl2byoKNjgnyCk4UIKop6zE6wFFs"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

data = {
    "model": "mistral-small",  
    "messages": [
        {"role": "user", "content": "Hello, how are you?"}
    ]
}

response = requests.post(API_URL, headers=headers, json=data)

print(response.json())'''
