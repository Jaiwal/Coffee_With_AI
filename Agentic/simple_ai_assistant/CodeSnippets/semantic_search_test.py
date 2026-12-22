from openai import OpenAI
from dotenv import load_dotenv
import os   
import numpy as np

load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

def get_embedding(text):
    response=client.embeddings.create(
        model=os.getenv("EMBEDDING_MODEL"),
        input=text
    )
    return response.data[0].embedding

def cosine_similarity(A, B):
    "returns the cosine similarity between two vectors"
    return np.dot(A, B) / (np.linalg.norm(A) * np.linalg.norm(B))

text1="I belong to Shree Ji"
text2="Shree Ji is mine"
text3="I belong to the world"

embedding1=get_embedding(text1)
embedding2=get_embedding(text2)
embedding3=get_embedding(text3)

similarity12=cosine_similarity(embedding1, embedding2)
print(f"Cosine similarity between '{text1}' and '{text2}': {similarity12}")


similarity23=cosine_similarity(embedding1, embedding3)
print(f"Cosine similarity between '{text1}' and '{text3}': {similarity23}")