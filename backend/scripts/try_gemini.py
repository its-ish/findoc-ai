from google import genai

from app.config import settings

client = genai.Client(api_key=settings.gemini_api_key)
print(client.models.generate_content(model=settings.gemini_model, contents="Say hello").text)