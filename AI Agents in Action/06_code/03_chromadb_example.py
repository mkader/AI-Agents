'''
1. pip install chromadb

I installed "tokenizers>=1.0.1", check by pip show tokenizers

Run the below code, i got the error "AttributeError: 'tokenizers.Tokenizer' object has no attribute 'enable_truncation' in add."

Error reason 
    Your error is coming from ChromaDB's default embedding function (ONNX MiniLM), not from your collection.add() code.
    Your Python code is valid. 
    The problem is a compatibility issue between ChromaDB's ONNX embedding implementation and the installed tokenizers package.
    The failure occurs here: "tokenizer.enable_truncation(max_length=256)"

Since you're using Python 3.14 and MCP 2.3.0, Don't downgrade MCP or Python just to fix this.

Fix 1:
    ChromaDB's default ONNX MiniLM embedding function expects the older Tokenizers API.
    Downgrade only Tokenizers
        python -m pip uninstall -y tokenizers
        python -m pip install "tokenizers==0.23.3"
    Don't uninstall or downgrade MCP, Python, or ChromaDB.

Fix 2:
    By Adding Azure Open AI Embeddings to your collection.
    https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/06_code/03_document_query_chromadb.py
'''
import os, asyncio, chromadb

async def Example1_GetStarted():
    # 1.Create a Chroma Client
    chroma_client = chromadb.Client()

    # 2. Create a collection
    # Collections will store your embeddings, documents, and any additional metadata. 
    # Collections index your embeddings and documents, and enable efficient retrieval and filtering. 
    collection = chroma_client.create_collection(name="my_collection")
    
    # 3. Add some text documents to the collection
    # Chroma will store your text and handle embedding and indexing automatically. 
    # Customize the embedding model. must provide unique string IDs for your documents.
    collection.add(
        ids=["id1", "id2"],
        documents=[
            "This is a document about pineapple",
            "This is a document about oranges"
        ]
    )

    # 4. Query the collection
    # You can query the collection with a list of query texts, and Chroma will return the n most similar results.
    # If n_results is not provided, Chroma will return 10 results by default. Here we only added 2 documents, so we set n_results=2.
    results = collection.query(
        query_texts=["This is a query document about hawaii"], # Chroma will embed this for you
        n_results=2 # how many results to return
    )

    # 5. Inspect Results
    # See that our query about hawaii is semantically most similar to the document about pineapple.
    '''
    {
    'documents': [[
        'This is a document about pineapple',
        'This is a document about oranges'
    ]],
    'ids': [['id1', 'id2']],
    'distances': [[1.0404009819030762, 1.243080496788025]],
    'uris': None,
    'data': None,
    'metadatas': [[None, None]],
    'embeddings': None,
    }
    '''
    print(results)

async def Example2_GetStarted():
    chroma_client = chromadb.Client()
    
    # switch \`create_collection\` to \`get_or_create_collection\` to avoid creating a new collection every time
    collection = chroma_client.get_or_create_collection(name="my_collection")

    # switch \`add\` to \`upsert\` to avoid adding the same documents every time
    collection.upsert(
        documents=[
            "This is a document about pineapple",
            "This is a document about oranges"
        ],
        ids=["id1", "id2"]
    )

    results = collection.query(
        query_texts=["This is a query document about florida"], # Chroma will embed this for you
        n_results=2 # how many results to return
    )

    print(results)

async def Example3_ChromaClients():
    # The CloudClient can be instantiated just with the API key argument. 
    client = chromadb.CloudClient(
        tenant='Tenant ID',
        database='Database name',
        api_key='Chroma Cloud API key'
    )

    # If you set the CHROMA_API_KEY, CHROMA_TENANT, and the CHROMA_DATABASE environment variables, simply instantiate a CloudClient with no arguments:
    client = chromadb.CloudClient()

    # Connecting to a non-default region
    # By default, CloudClient connects to api.trychroma.com (AWS us-east-1). 
    # To target a database in another region — for example, our GCP europe-west1 region
    client = chromadb.CloudClient(
        cloud_host='europe-west1.gcp.trychroma.com',
        cloud_port=443,
        api_key='Chroma Cloud API key',
        tenant='Tenant ID',
        database='Database name',
    )

    # In-Memory Client
    # In Python, you can run a Chroma server in-memory and connect to it with the ephemeral client:
    # The Client() method starts a Chroma server in-memory and also returns a client with which you can connect to it.
    client = chromadb.Client()

    # This is a great tool for experimenting with different embedding functions and retrieval techniques in a Python notebook, for example. 
    # If you don’t need data persistence, the ephemeral client is a good choice for getting up and running with Chroma.

    # Persistent Client
    # You can configure Chroma to save and load the database from your local machine, using the PersistentClient.
    # Data will be persisted automatically and loaded on start (if it exists).
    # The path is where Chroma will store its database files on disk, and load them on start. If you don’t provide a path, the default is .chroma
    client = chromadb.PersistentClient(path="/path/to/save/to")

    
    # The client object has a few useful convenience methods.
    # heartbeat() - returns a nanosecond heartbeat. Useful for making sure the client remains connected.
    # reset() - empties and completely resets the database. WARNING: This is destructive and not reversible.
    client.heartbeat()
    client.reset()

async def Example4_SparseVectorSearch():
    # Example 1 Sparse vector search - Lexical search (BM25, SPLADE)
    # configure client and collection for sparse embeddings (BM25, SPLADE)

    #create chroma database client
    chroma_client = chromadb.Client()
    #create a collection
    collection = chroma_client.create_collection(name="col_example1_sparse_vector_search")

    # Add documents with sparse embeddings (BM25, SPLADE)
    collection.add(
        ids=["id1", "id2"],
        documents=["Document about databases", "ML tutorial"]
    )

    # Query with sparse vector
    sparse_rank = Knn(query="fox animal", key="sparse_embedding")

    # Build and execute search
    search = (Search()
        .rank(sparse_rank)
        .limit(10)
        .select(K.DOCUMENT, K.SCORE))

    results = collection.search(search)

async def Example5_Vectorsearch():
    # Vector search - Semantic similarity search
    client = chromadb.Client()

    collection = client.get_or_create_collection(
        name="my_collection_example5"
    )

    # Add documents with embeddings
    collection.add(
        ids=["id1", "id2"],
        documents=["This is a document", "Another doc"],
        embeddings=[[1.2, 2.3], [3.4, 4.5]]
    )

    # Query by vector similarity
    results = collection.query(
        query_embeddings=[[1.1, 2.2]],
        n_results=10
    )

    print(results)

async def Example6_FullTextSearch():
    # Full-text search - Trigram and regex search
    client = chromadb.Client()

    collection = client.get_or_create_collection(
        name="my_collection_example6"
    )

    # Add documents
    collection.add(
        ids=["id1", "id2"],
        documents=["Database systems", "Machine learning"]
    )

    # Full-text search
    results = collection.get(
        where_document={"$contains": "database"}
    )

    # Regex search
    regex_results = collection.get(
        where_document={
        "$regex": "^data.*"
    }
    )

    print(results)
    print(regex_results)

async def Example7_MetadataSearch():
    # Metadata search -  Filtering and faceted search
    client = chromadb.Client()

    collection = client.get_or_create_collection(
        name="my_collection_Example7"
    )

    # Add documents with metadata
    collection.add(
        ids=["id1", "id2"],
        documents=["Doc 1", "Doc 2"],
        metadatas=[
            {"category": "tech", "year": 2024},
            {"category": "science", "year": 2023}
        ]
    )

    # Filter by metadata
    results = collection.query(
        query_embeddings=[[1.1, 2.2]],
        where={
            "category": {"$eq": "tech"},
            "year": {"$gte": 2024}
        },
        n_results=10
    )

    print(results)


if __name__ == "__main__":
    #asyncio.run(Example1_GetStarted())
    #asyncio.run(Example2_GetStarted())
    #asyncio.run(Example3_ChromaClients()) # Not working
    #asyncio.run(Example4_SparseVectorSearch()) # Not working
    #asyncio.run(Example5_Vectorsearch())
    #asyncio.run(Example6_FullTextSearch()) # No Results
    asyncio.run(Example7_MetadataSearch()) # Not working
