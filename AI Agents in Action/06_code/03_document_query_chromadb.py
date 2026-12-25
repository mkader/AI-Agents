import os, asyncio, chromadb
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

azure_client = AzureOpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

azure_embedding_model ="text-embedding-3-small"

client = azure_client
embedding_model_name = azure_embedding_model

def get_embedding(text):
    text = text.replace("\n", " ")
    return client.embeddings.create(input = [text], model=embedding_model_name).data[0].embedding

# Sample documents
documents = [
    "The sky is blue and beautiful.",
    "Love this blue and beautiful sky!",
    "The quick brown fox jumps over the lazy dog.",
    "A king's breakfast has sausages, ham, bacon, eggs, toast, and beans",
    "I love green eggs, ham, sausages and bacon!",
    "The brown fox is quick and the blue dog is lazy!",
    "The sky is very blue and the sky is very beautiful today",
    "The dog is lazy but the brown fox is quick!"
]

# Generate embeddings for each document
embeddings = [get_embedding(doc) for doc in documents]
ids = [f"id{i}" for i in range(len(documents))]

#create chroma database client
chroma_client = chromadb.Client()
#create a collection
collection = chroma_client.create_collection(name="documents")

collection.add(
    embeddings=embeddings,
    documents=documents,    
    ids=ids
)

def query_chromadb(query, top_n=2):
    """Returns the text of the top 2 results from the ChromaDB collection
    """    
    query_embedding = get_embedding(query)
    results = collection.query(
        query_embeddings=[query_embedding],    
        n_results=top_n
    )
    return [(id, score, text) for id, score, text in 
            zip(results['ids'][0], results['distances'][0], results['documents'][0])]
        

# Input Loop for Search Queries
while True:
    query = input("Enter a search query (or 'exit' to stop): ")
    if query.lower() == 'exit':
        break
    top_n = int(input("How many top matches do you want to see? "))
    search_results = query_chromadb(query, top_n)
    
    print("Top Matched Documents:")
    for id, score, text in search_results:
        print(f"ID:{id} TEXT: {text} DISTANCE: {round(score, 2)}")

    print("\n")

'''
Enter a search query (or 'exit' to stop): dogs are lazy
How many top matches do you want to see? 3
Top Matched Documents:
ID:id5 TEXT: The brown fox is quick and the blue dog is lazy! DISTANCE: 0.8
ID:id7 TEXT: The dog is lazy but the brown fox is quick! DISTANCE: 0.82
ID:id2 TEXT: The quick brown fox jumps over the lazy dog. DISTANCE: 0.98


Enter a search query (or 'exit' to stop): sky blue
How many top matches do you want to see? 3
Top Matched Documents:
ID:id0 TEXT: The sky is blue and beautiful. DISTANCE: 0.87
ID:id1 TEXT: Love this blue and beautiful sky! DISTANCE: 0.95
ID:id6 TEXT: The sky is very blue and the sky is very beautiful today DISTANCE: 0.96


Enter a search query (or 'exit' to stop): java
How many top matches do you want to see? 3
Top Matched Documents:
ID:id2 TEXT: The quick brown fox jumps over the lazy dog. DISTANCE: 1.72
ID:id3 TEXT: A king's breakfast has sausages, ham, bacon, eggs, toast, and beans DISTANCE: 1.78
ID:id0 TEXT: The sky is blue and beautiful. DISTANCE: 1.8


Enter a search query (or 'exit' to stop): coffee
How many top matches do you want to see? 3
Top Matched Documents:
ID:id3 TEXT: A king's breakfast has sausages, ham, bacon, eggs, toast, and beans DISTANCE: 1.47
ID:id2 TEXT: The quick brown fox jumps over the lazy dog. DISTANCE: 1.58
ID:id5 TEXT: The brown fox is quick and the blue dog is lazy! DISTANCE: 1.58


Enter a search query (or 'exit' to stop): election
How many top matches do you want to see? 3
Top Matched Documents:
ID:id6 TEXT: The sky is very blue and the sky is very beautiful today DISTANCE: 1.77
ID:id4 TEXT: I love green eggs, ham, sausages and bacon! DISTANCE: 1.77
ID:id0 TEXT: The sky is blue and beautiful. DISTANCE: 1.8

'''
