from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

key = os.getenv('GEMINI_API_KEY')
client = genai.Client(api_key=key)

# Try newer models
models_to_try = [
    'models/gemini-3.5-flash',
    'models/gemini-flash-latest',
    'models/gemini-3-flash-preview',
    'models/gemini-3.1-flash-lite',
]

for model in models_to_try:
    try:
        response = client.models.generate_content(model=model, contents="Say hello in one word")
        print(f"SUCCESS with {model}: {response.text}")
        break
    except Exception as e:
        print(f"FAILED {model}: {str(e)[:80]}")
