from sentence_transformers import SentenceTransformer
import chromadb
import os

model = SentenceTransformer('all-MiniLM-L6-v2')
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection("knowledge")

def initialize_knowledge():
    """Initial load of data.txt only if collection is empty."""
    if collection.count() > 0:
        return  # Already has data, skip to avoid duplicates
    data_path = os.path.join(os.path.dirname(__file__), "data.txt")
    if os.path.exists(data_path):
        with open(data_path, "r") as f:
            docs = [line.strip() for line in f.readlines() if line.strip()]
        if docs:
            add_documents(docs)

def add_documents(docs):
    """Adds a list of strings to the knowledge base."""
    ids = [str(collection.count() + i) for i in range(len(docs))]
    embeddings = model.encode(docs).tolist()
    collection.add(
        documents=docs,
        embeddings=embeddings,
        ids=ids
    )

def clear_knowledge():
    """Resets the collection."""
    global collection
    client.delete_collection("knowledge")
    collection = client.create_collection("knowledge")

def search(query, n_results=6):
    """Searches for relevant documents."""
    if collection.count() == 0:
        return ""
    
    query_embedding = model.encode(query).tolist()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, collection.count())
    )
    
    context = "\n".join(results['documents'][0])
    return context

# Initial load
initialize_knowledge()