import chromadb

chroma=chromadb.Client()

zorvex_collection=chroma.get_or_create_collection("zorvex_knowledge_base")

zorvex_collection.add(
    ids=["c0","c1","c2","c3"],
    documents=[
        "Leave policy: Employees are entitled to 20 days of paid leave per year. Leave requests must be submitted at least 2 weeks in advance and approved by the manager.",
        "Travel policy: Employees can claim travel expenses for business trips. Receipts must be submitted within 30 days of the trip. The company reimburses transportation, lodging, and meal expenses up to the approved budget.",
        "Medical cover: The company provides health insurance coverage for employees and their dependents. Employees must enroll during the open enrollment period. The insurance covers hospitalization, outpatient care, and prescription medications.",
        "Hiring process: The hiring process includes resume screening, phone interviews, and in-person interviews. Candidates must provide references and complete any required assessments. The HR team will communicate the final decision within two weeks of the final interview."
    ]  
)

results=zorvex_collection.query(
    query_texts=["What is the leave policy?","How do I claim travel expenses?"],
    n_results=1
)

print(results["documents"][0])