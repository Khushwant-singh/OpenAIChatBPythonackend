from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

my_api_key = os.getenv("OPEN_API_KEY")
print ("Api key has been loaded successfully.")

client = OpenAI(api_key=my_api_key) # Initialize the OpenAI client with the API key
completion =  client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {
            "role": "user", 
            "content": "Write a one-sentence story about Sikhs."
        }
    ]   
)
print("response received:", completion.choices[0].message.content)
print("Chat completion request sent successfully.")