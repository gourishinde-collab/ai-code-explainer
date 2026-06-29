import os
from dotenv import load_dotenv
from google import genai

# Load the secret key from our .env file into memory
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Create a connection to Gemini using our key
client = genai.Client(api_key=api_key)

# Send a simple test message
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Say hello in one short sentence."
)

# Print whatever Gemini replied with
print(response.text)