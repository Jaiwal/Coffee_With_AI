import os
from openai import OpenAI

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

stream = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[
        {
            "role":"system",
            "content":"You are a helpful assistant. Answer within 50 words always."
        },
        {
            "role":"user",
            "content":"What is the weather of pune?"
        }
    ],
    stream=True
)

full_response = ""
for chunk in stream:
    if not chunk.choices:
        continue
    peice = chunk.choices[0].delta.content
    if peice:
        full_response += peice  
        print(peice, end="", flush=True)    

print(full_response)