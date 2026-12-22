import os
import numpy
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBEDDING_MODEL=os.getenv("EMBEDDING_MODEL")
KB_FOLDER=os.getenv("KB_FOLDER")

#get emebding for a given text using the embedding model
def get_embedding(text, model=EMBEDDING_MODEL):
    response=client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
    )
    return response.data[0].embedding   

#get the most relevant document from the list of documents based on the query
def cosine_similarity(vec1, vec2):
    return numpy.dot(vec1, vec2)/(numpy.linalg.norm(vec1)*numpy.linalg.norm(vec2))
    

#load documents from KB_FOLDER and create embeddings for each document

def load_documents(folder=KB_FOLDER):
    documents=[]
    for filename in os.listdir(folder):
        if filename.endswith(".txt"):
            with open(os.path.join(folder, filename), "r") as f:
                documents.append({
                    "source": filename,
                    "text": f.read()
                })
    return documents

#add emebeddings to each document
def add_embeddings(documents, model=EMBEDDING_MODEL):
    for doc in documents:
        vector=get_embedding(doc["text"], model=model)
        doc["vector"]=vector
    return documents


#search for the most relevant document based on the query
def search(query, documents,top_k=3):
    query_vector=get_embedding(query)
    results=[]
    for doc in documents:
        score=cosine_similarity(query_vector, doc["vector"])
        results.append({
            "source": doc["source"],
            "text": doc["text"],
            "score": float(score),
            "size": len(doc["text"])
        })
    results=sorted(results, key=lambda x: x["score"], reverse=True)
    return results[:top_k]


def test_search(user_query,documents,top_k=3):
    print(f"Searching for: {user_query}")

    results=search(user_query, documents, top_k=top_k)
    for i, result in enumerate(results):
        print(f"Result {i+1}:")
        print(f"Source: {result['source']}")
        print(f"Score: {result['score']}")
        print(f"Size: {result['size']}")
        print(f"Text: {result['text'][:200]}...")  # Print first 200 characters


documents=load_documents(KB_FOLDER)
documents=add_embeddings(documents, EMBEDDING_MODEL)

print(f"We have embedded {len(documents)} documents from the knowledge base.")


user_query="how many days for maternity leave ?"
test_search(user_query, documents, top_k=3)