import os, asyncio, chromadb, uuid, tiktoken
from pathlib import Path
from dotenv import load_dotenv
from openai import AzureOpenAI, AsyncAzureOpenAI
from agents import Agent, Runner, function_tool, OpenAIChatCompletionsModel
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction

load_dotenv()

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

azure_llm_model = OpenAIChatCompletionsModel(
    model="gpt-4.1",
    openai_client=azure_client,
)


# 2. Azure OpenAI Embedding Function for ChromaDB
azure_embedding_function = OpenAIEmbeddingFunction(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_base=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_type="azure",
    api_version="2025-03-01-preview",
    deployment_id="text-embedding-3-small",  # Replace with your Azure embedding deployment name
    model_name="text-embedding-3-small",
)

llm_model = azure_llm_model
llm_embedding_function = azure_embedding_function

# ------------------------------------------------------------------
# 1. Load + chunk the script
# ------------------------------------------------------------------
script_text = Path("back_to_the_future.txt").read_text(encoding="utf-8")

def simple_chunk(text, max_tokens=200):
    tokenizer = tiktoken.get_encoding("cl100k_base")
    words, chunk, chunks = text.split(), [], []
    for w in words:
        if len(tokenizer.encode(" ".join(chunk + [w]))) > max_tokens:
            chunks.append(" ".join(chunk))
            chunk = [w]
        else:
            chunk.append(w)
    if chunk:
        chunks.append(" ".join(chunk))
    return chunks


docs = simple_chunk(script_text, max_tokens=200)

# ------------------------------------------------------------------
# 2. Create (or connect to) a Chroma collection with OpenAI embeddings
# ------------------------------------------------------------------
chroma_client = chromadb.PersistentClient(
    path="chroma_script_store"  # on-disk so we reuse later
)
collection_name = "bttf_script"

'''
original code # Try to get existing collection first
try:
    collection = client.get_collection(collection_name)
except Exception:
    # Collection doesn't exist, create it without embedding function
    collection = client.create_collection(name=collection_name)
    
AttributeError: 'tokenizers.Tokenizer' object has no attribute 'enable_truncation' in add.

Error Reason
when you create a Chroma collection without an embedding_function, Chroma falls back to its default local ONNX model (all-MiniLM-L6-v2), which is crashing due to a local tokenizers version mismatch.
Instead of letting Chroma use its broken local default, pass Chroma's OpenAIEmbeddingFunction configured for Azure directly into get_or_create_collection(). 
That forces Chroma to generate embeddings via your Azure OpenAI deployment during both .add() and .query().
Fixed code below 
'''

try:
    existing = chroma_client.get_collection(collection_name)
    if existing.count() == 0:
        chroma_client.delete_collection(collection_name)
except Exception:
    pass

collection = chroma_client.get_or_create_collection(
    name=collection_name,
    embedding_function=llm_embedding_function
)

# Populate once (skip if already populated)
if collection.count() == 0:
    collection.add(ids=[str(uuid.uuid4()) for _ in docs], documents=docs)

# ------------------------------------------------------------------
# 3. Define a semantic search tool that queries Chroma
# ------------------------------------------------------------------
@function_tool
def search_script(query: str, top_k: int = 3) -> str:
    res = collection.query(query_texts=[query], n_results=top_k)
    if res and "documents" in res and res["documents"] and res["documents"][0]:
        return "\n\n".join(res["documents"][0])  # combine best chunks
    return "No relevant documents found."


# ------------------------------------------------------------------
# 4. Build the agent
# ------------------------------------------------------------------
agent = Agent(
    name="Script Agent",
    instructions=(
        "You answer questions about the movie *Back to the Future*.\n"
        "When needed, call the `search_script` tool to fetch passages, "
        "then cite or paraphrase them in your answer."
    ),
    tools=[search_script],
    model=llm_model,
)

# ------------------------------------------------------------------
# 5. Ask a question
# ------------------------------------------------------------------
query = "Where does Doc tell Marty to meet him, and at what time?"
result = Runner.run_sync(agent, query)
print("\n--- ANSWER ---\n", result.final_output)

query = "What happens at 1:15AM"
result = Runner.run_sync(agent, query)
print("\n--- ANSWER ---\n", result.final_output)

'''
--- ANSWER ---
 Doc tells Marty he will pick him up in front of the school at midnight. Marty shouldn't be late because they're cutting it close and have a long drive ahead. This is the planned meeting time and place for their experiment with the time machine. 

(Source: script excerpt)

--- ANSWER ---
 It appears there is no major event or scene at exactly 1:15 AM specifically mentioned in the script passages I found. However, “Back to the Future” is famous for its events around 1:20 AM, which is the critical time when lightning is supposed to strike the clock tower, allowing Marty to return to 1985.

If you meant something close to this time or want details about what’s happening around 1:15 AM, let me know, and I’ll search for more details or clarify!
'''
