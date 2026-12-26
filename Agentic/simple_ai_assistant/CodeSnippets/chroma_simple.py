import chromadb
import os
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBEDDING_MODEL=os.getenv("EMBEDDING_MODEL")

#gets the embedding of a given text using the embedding model
def get_embedding(text,model=EMBEDDING_MODEL):
    response=client.embeddings.create(
        model=model,
        input=text
    )
    return response.data[0].embedding


chunks={
    "c0":"Leave policy: Employees are entitled to 20 days of paid leave per year. Leave requests must be submitted at least 2 weeks in advance and approved by the manager.",
    "c1":"Travel policy: Employees can claim travel expenses for business trips. Receipts must be submitted within 30 days of the trip. The company reimburses transportation, lodging, and meal expenses up to the approved budget.",
    "c2":"Medical cover: The company provides health insurance coverage for employees and their dependents. Employees must enroll during the open enrollment period. The insurance covers hospitalization, outpatient care, and prescription medications.",
    "c3":"Hiring process: The hiring process includes resume screening, phone interviews, and in-person interviews. Candidates must provide references and complete any required assessments. The HR team will communicate the final decision within two weeks of the final interview."
}

ids=list(chunks.keys())
documents=list(chunks.values())

embeddings=[]
for s in documents:
    embedding=get_embedding(s)
    embeddings.append(embedding)


chroma=chromadb.PersistentClient(path="./chromaDBStorage")

zorvex_collection=chroma.get_or_create_collection(name="zorvex_collection",
                                                  configuration={
                                                      "hnsw":{
                                                          "space":"cosine"
                                                      }
                                                  })

zorvex_collection.upsert(
    ids=ids,
    documents=documents,
    embeddings=embeddings
)       

query="when do we get leave"
query_embedding=get_embedding(query)

results=zorvex_collection.query(
    query_embeddings=[query_embedding],
    n_results=1
)

print(results["documents"][0])