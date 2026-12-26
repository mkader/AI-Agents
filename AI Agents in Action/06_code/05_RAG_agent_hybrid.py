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
def search_script_with_vector_similarity(query: str, top_k: int = 3) -> str:
    """Search the script using vector similarity (semantic search)."""
    res = collection.query(query_texts=[query], n_results=top_k)
    if res and "documents" in res and res["documents"] and res["documents"][0]:
        # Format results with clear separation and reference markers
        formatted_results = []
        for i, doc in enumerate(res["documents"][0]):
            formatted_results.append(f"[Reference {i + 1}]\n{doc}")
        return "\n\n".join(formatted_results)
    return "No relevant documents found."

@function_tool
def search_script_with_keyword(query: str, top_k: int = 3) -> str:
    """Search the script using basic keyword matching."""
    # Convert query to lowercase for case-insensitive search
    query_lower = query.lower()

    # Split query into individual words (remove short words)
    query_words = [word.strip() for word in query_lower.split() if len(word.strip()) > 2]

    if not query_words:
        return "No relevant documents found."

    # Score each document based on keyword matches
    scored_docs = []
    for i, doc in enumerate(docs):
        doc_lower = doc.lower()
        score = 0

        # Count exact phrase matches (highest weight)
        if query_lower in doc_lower:
            score += 10

        # Count individual word matches
        for word in query_words:
            # Count occurrences of each word
            word_count = doc_lower.count(word)
            score += word_count * 2

        # Boost score for documents with multiple query words
        words_found = sum(1 for word in query_words if word in doc_lower)
        if len(query_words) > 1 and words_found > 1:
            score += words_found

        if score > 0:
            scored_docs.append((score, doc))

    # Sort by score (descending) and return top_k
    scored_docs.sort(key=lambda x: x[0], reverse=True)

    # Format results with clear reference markers
    if scored_docs:
        formatted_results = []
        for i, (score, doc) in enumerate(scored_docs[:top_k]):
            formatted_results.append(f"[Reference {i + 1}]\n{doc}")
        return "\n\n".join(formatted_results)
    return "No relevant documents found."

# ------------------------------------------------------------------
# 4. Build the agent with hybrid search capabilities
# ------------------------------------------------------------------
agent = Agent(
    name="Script Agent",
    instructions="""
You answer questions about the movie *Back to the Future*.
You have access to two search tools:
1. `search_script_with_vector_similarity` - Use for
   semantic/conceptual searches
2. `search_script_with_keyword` - Use for exact
   word/phrase searches
Use both tools when appropriate to get comprehensive
results.

IMPORTANT: You must always provide exact references
from the script.
- Quote relevant passages directly from the search
  results
- Use the [Reference X] markers to cite specific
  passages
- Do not make up information that isn't in the script
- If the script doesn't contain the requested
  information, say so clearly
- Always ground your answers in the actual script text
  provided by the search tools

Format your answers like this:
Based on the script:
[Quote from Reference 1]: "exact text from script"
[Quote from Reference 2]: "exact text from script"

Your interpretation: [your analysis based on the
quotes]
""",
    tools=[search_script_with_vector_similarity, search_script_with_keyword],
    model=llm_model
)

# ------------------------------------------------------------------
# 5. Test hybrid search with various queries
# ------------------------------------------------------------------
queries = [
    "Where does Doc tell Marty to meet him, and at what time?",
    "What happens at 1:15 AM",
    "one minute fifteen seconds",
    "Who is Doc Brown?",
    "time machine",
    "DeLorean",
]

for query in queries:
    print(f"\n{'=' * 60}")
    print(f"QUERY: {query}")
    print("=" * 60)
    result = Runner.run_sync(agent, query)
    print("\n--- ANSWER ---\n", result.final_output)
  
'''
Explanation:
    The embedding model converts script chunks into numerical vectors. For example:
    "Doc tells Marty to meet him at the mall"
                      |
                      v
               Embedding Model
                      |
                      v
           [0.12, 0.45, 0.78, ...]

    ChromaDB stores these vectors and uses them to find semantically related script passages.
    Make sure deployment_id matches your actual Azure embedding deployment name.
'''

'''
Create semantic search tool
    Input: Where does Doc tell Marty to meet him?
    The vector search finds passages that have similar meaning, even if the exact words in the question aren't present.
    For example, it may find a passage containing: Meet me at the shopping mall...
    This is the advantage of semantic search.
'''

'''
Create keyword search tool
    Semantic search is good for understanding meaning. However, sometimes we need exact words or phrases.
    For example: 1:15 AM, DeLorean, one minute fifteen seconds
    Use keyword search for this.

How this works:
    Suppose the user searches: What happens at 1:15 AM?
    The keyword search checks each chunk for matching words and phrases.
    It gives higher scores to: Exact phrase matches, Individual keyword matches, Chunks containing multiple query words.
    The highest-scoring chunks are returned.
    Note: This is basic keyword matching, not a full-text search engine such as BM25.
'''
'''
Create the AI Agent
    Now combine both search tools.

What is the Agent doing?
    The agent acts as the decision-maker.
    When you ask a question, it decides which search tool to call and uses the returned script passages to formulate an answer.
'''
'''
============================================================
QUERY: Where does Doc tell Marty to meet him, and at what time?
============================================================
query_lower: meet / query_words: ['meet']
doc_lower 25
  doc_lower 25: score 10
  doc_lower 25: word_count 1 for word 'meet'  & score 12 
  doc_lower 25: words_found 1
scored_docs: [(12, "GEORGE..."), (12, "the..."), (12, "MAR..."), (12, "BIFF...")]
============================================
query_lower: doc meet time / query_words: ['doc', 'meet', 'time']
doc_lower 0
  doc_lower 0: word_count 0 for word 'doc'
  doc_lower 0: word_count 0 for word 'meet'
  doc_lower 0: word_count 2 for word 'time' & score 4
  doc_lower 0: words_found 1
doc_lower 25
  doc_lower 25: word_count 0 for word 'doc'
  doc_lower 25: word_count 1 for word 'meet' & score 2
  doc_lower 25: word_count 1 for word 'time' & score 4
  doc_lower 25: words_found 2 
  doc_lower 25: score2: 6
'''
'''
============================================================
QUERY: Where does Doc tell Marty to meet him, and at what time?
============================================================

--- ANSWER ---
 Based on the script:

[Quote from Reference 1]: "Now Marty and the Professor get out of the car. Marty stares at the incredible house, very impressed. MARTY Jeez---this is where you used to live, huh? You must have been rich! PROF. BROWN Must have been? Used to live? I do live here. MARTY Oh, yeah, well, there's a mall here now---I mean, there will be. PROF. BROWN A mall? MARTY Yeah, a shopping mall. You know, a shopping mall? ... They are walking toward the front door."
[Quote from Reference 1]: "beautiful 1937 PACKARD pulls up to the mansion. MARTY (V.O.) ...and the flux capacitor is hooked into this thing that looks like a condenser with a lens on it..."

[Quote from Reference 3]: "Pro, the sun's out! PROF. BROWN Oh, right, right. MARTY Jeez, for a guy with a ton of clocks, you sure don't pay much attention to time. ... As he talks, Brown walks toward Marty PROF. BROWN (CONT’D) I believe time to be its own dimension...to be contained...to be controlled... Marty has had enough of the Professor’s rambling. He’s heading down the stairway. MARTY Catch you later! Marty is gone."

Your interpretation:
The script shows Marty and Doc (Professor Brown) meeting at Doc's mansion, which Marty remarks will eventually become a mall, though no direct reference is found for a specific meeting at "Twin Pines Mall" or an exact meeting time in the quotes retrieved. If you are looking for "Twin Pines Mall, at 1:15 AM," that exact phrase does not appear in these passages. The closest references describe Doc's mansion and discussions about time but do not specify a particular time or exact meeting location. If you need the explicit reference of Doc telling Marty to meet at Twin Pines Mall at a certain time, the script does not contain it in the above results.

============================================================
QUERY: What happens at 1:15 AM
============================================================

--- ANSWER ---
 Based on the script:
There were no direct references found for "1:15 AM".

However, the script contains countdown and detonation sequences, but the closest matching times mentioned are:
[Quote from Reference 3]: "It’s 11:30 hours, and a flurry of activity. TIMEKEEPER Coming up on exactly 30 minutes to detonation. Lock all timing"
[Quote from Reference 1]: "TIMEKEEPER T-minus fourteen minutes. TECH #1 Lock all arming circuits."

Your interpretation: The script does not explicitly mention any event occurring at 1:15 AM. All references to timing or countdowns relate to the nuclear test control room and not to 1:15 AM specifically. If you need details about another time or want to clarify the context, please let me know.

============================================================
QUERY: one minute fifteen seconds
============================================================

--- ANSWER ---
 Based on the script:
[Quote from Reference 1]: "One minute, fifteen seconds! TECH #1 Release final safety."
[Quote from Reference 3]: "Detonation Control is a flurry of activity. TIMEKEEPER T-minutes 3 minutes, 30 seconds."

Your interpretation: The phrase "one minute, fifteen seconds" appears during a tense sequence involving the detonation control team. At this point, the Timekeeper calls out "One minute, fifteen seconds!" as TECH #1 releases the final safety, indicating that they are close to the moment of detonation or a critical event. This is part of the countdown, emphasizing urgency and tension in the scene.

============================================================
QUERY: Who is Doc Brown?
============================================================

--- ANSWER ---
 Based on the script:

[Quote from Reference 1]: "PROFESSOR BROWN as a young man! He’s well dressed, less eccentric in manner, and seems much more self confident than his older self. It is Brown who is administering the salts... MARTY Professor? Professor Brown? BROWN You know me?... PROF. BROWN Ssshhh! Brown isn’t sure whether to believe him. Now the FAMILY approaches---MR. BAINES, his wife Stella and daughter Eileen. MR. BAINES Is he all right? The Professor straightened up. BROWN He will be. Simple inebriation, is all."

[Quote from Reference 2]: "Professor Brown hops out of the Aero-mobile. He’s 30 years older than when we last saw him...but he seems a little different from the eccentric Professor we knew earlier. He’s not brittle and old, but energetic and lively. He’s a man who’s got the world on a string. PROF. BROWN Marty! You're here! Right on time! How are you? Feeling okay?... 30 years! God, I cannot believe it's been 30 years! Sure was a long time ago---longest I've ever had to wait for the results"

[Quote from Reference 3]: "Professor Brown is at his desk, again playing back the micro-cassette tape, listening to the section with the gunshots. He plays that portion over and over again, but he just can’t figure it out..."

Your interpretation:
Doc Brown, known in the script as Professor Brown, is an inventor and scientist responsible for creating the time machine in Back to the Future. He is portrayed both as a young, self-confident man and as an older, energetic individual who is less eccentric than his younger self. He helps Marty, the protagonist, navigate the challenges of time travel and plays a crucial role in orchestrating Marty’s journey back to the future. His character is marked by scientific curiosity, responsibility, and a mix of eccentricity and wisdom.

============================================================
QUERY: time machine
============================================================

--- ANSWER ---
 Based on the script:
[Quote from Reference 1]: "So I am going to send Shemp 24 hours into the future. You can assist me, if you like. MARTY Sure. The Professor exits the Time Machine room into his main laboratory. Marty sees that he’s gone, so he tears the racing results from the Sports Page, circles the date, and sticks the clipping into Shemp’s pocket. Again making sure that the Professor isn’t watching, Marty flips the polarity switch to “-“." [Reference 2]

[Quote from Reference 2]: "POLARITY SWITCH on the Time Machine, which is in the “+” position. MARTY (very excited) Jeez, Professor, you've got a gold mine here!... PROF. BROWN The future, Marty, the future is everything. I built this..." [Reference 2]

[Quote from Reference 3]: "You see, I never rebuilt the Time Machine after it was destroyed in 1952. I decided that experimenting with time and possibly changing history was too risky. Anyway, experiments in time travel were banned in all 87 states after the governor of Cuba caught Dr. Feldstein fooling around in the Bermuda Triangle---that was back in '64." [Reference 1]

Your interpretation: The Time Machine is a central invention in the movie. Professor Brown uses it to send “Shemp” into the future, and Marty tries to exploit it by putting racing results in Shemp’s pocket. The machine features a polarity switch ("+” and “-“ positions) and operates in a dedicated Time Machine room. Professor Brown expresses concern about altering history, citing the serious risks of time travel. He recounts that he chose not to rebuild the Time Machine after its destruction in 1952 due to these risks, and mentions a ban on time travel experiments, highlighting the machine’s significance and the ethical responsibilities tied to its use.

============================================================
QUERY: DeLorean
============================================================

--- ANSWER ---
 Based on the script:
[Quote from Reference 1]: "Professor Brown’s Aero-Mobile descends and lands on the street in front of the house. In the background are other streamlined flying cars, buses and trucks. INT. BROWN’S AERO-MOBILE – MARTY, BROWN PROF. BROWN Go on in. I'll be with you as soon as I adjust this blasted flow capacitor." [Reference 1]

[Quote from Reference 2]: "PROF. BROWN Hop in, Marty. We've got a long drive ahead of us. Marty cautiously approaches the passenger door. MARTY What do you call this? PROF. BROWN A car. They both get in the car. INT. AERO-MOBILE – MARTY, PROF. BROWN The controls and the dashboard are in the streamlined moderne style of the late 40’s Futurism." [Reference 2]

[Quote from Reference 3]: "of a 1950’s car, but has 3 whitewalls, propellers, and stabilizing fins! Professor Brown is in the driver’s seat! On the rear deck of the craft is a Power Converter!" [Reference 3]

Your interpretation: The script passages describe Professor Brown's time machine car, referred to as an "Aero-mobile," which has characteristics of a futuristic 1950's car (with whitewalls, propellers, stabilizing fins, and a power converter). However, in these specific script references, the DeLorean by name is not mentioned. Instead, Professor Brown is seen driving what is called an "Aero-mobile," with features reminiscent of the DeLorean's iconic design, but not explicitly referred to as such in these passages. If you are looking for the specific mention of the DeLorean, the script excerpts provided do not contain it.
'''
