import os
import numpy
from openai import OpenAI
from dotenv import load_dotenv
import json
load_dotenv()


client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBEDDING_MODEL=os.getenv("EMBEDDING_MODEL")
KB_FOLDER=os.getenv("KB_FOLDER")
VECTOR_STORE_FILE=os.getenv("VECTOR_STORE_FILE")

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

#add emebeddings in the chunks
def add_embeddings(chunks, model=EMBEDDING_MODEL):
    for chunk in chunks:
        vector=get_embedding(chunk["text"], model=model)
        chunk["vector"]=vector
    return chunks


#search for the most relevant chunk based on the query
def search(query, chunks,top_k=3):
    query_vector=get_embedding(query)
    results=[]
    for chunk in chunks:
        score=cosine_similarity(query_vector, chunk["vector"])
        results.append(
            {
            "source": chunk["source"],
            "text": chunk["text"],
            "chunk_id":chunk["chunk_id"],
            "score": float(score),
            "size": len(chunk["text"])
        })
    results=sorted(results, key=lambda x: x["score"], reverse=True)
    return results[:top_k]

def test_search(user_query,chunks,top_k=3):
    print(f"Searching for: {user_query}")

    results=search(user_query, chunks, top_k=top_k)
    for i, result in enumerate(results):
        print(f"Source: {result['source']} - Chunk ID: {result['chunk_id']} - length: {result['size']} - Score: {result['score']:.2f}, text: {result['text']}")
        print()
        
def create_chunks():
    documents=load_documents(KB_FOLDER)
    chunks=[]
    for doc in documents:
        chunks.extend(chunk_document(doc))
    return chunks

def chunk_document(document):
    #take one file and create multiple chunks based on 2 new lines
    chunks=[]
    chunk_id=0
    for part in document["text"].split("\n\n"):
        part=part.strip()
        if part:
            chunks.append({
                "source": document["source"],
                "text": part,
                "chunk_id": chunk_id
            })
            chunk_id += 1
    return chunks

def save_vector_store(chunks):
    with open(VECTOR_STORE_FILE, "w",encoding="utf-8") as f:
        json.dump(chunks, f,indent=4)

def load_vector_store():
    with open(VECTOR_STORE_FILE, "r",encoding="utf-8") as f:
        chunks=json.load(f)
    return chunks

if os.path.exists(VECTOR_STORE_FILE):
    chunks=load_vector_store()
    print(f"Loaded {len(chunks)} chunks from the vector store.")
else:
    chunks=create_chunks()
    chunks=add_embeddings(chunks, EMBEDDING_MODEL)
    save_vector_store(chunks)
    print(f"Created and saved {len(chunks)} chunks to the vector store.")



user_query="what are benefits of maternity leaves ?"
test_search(user_query, chunks, top_k=3)