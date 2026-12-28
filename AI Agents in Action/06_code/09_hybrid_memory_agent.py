import os, asyncio, sys
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel
from agents.mcp import MCPServerStdio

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

llm_model = azure_llm_model

async def main():
    # Create memory server for graph-based memory
    memory_srv = MCPServerStdio(
        name="memory",
        params={
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-memory@2026.8.31"],
        },
        client_session_timeout_seconds=60,
    )

    # Create chroma server for semantic vector memory
    '''
    chroma_srv = MCPServerStdio(
        name="chroma",
        params={
            "command": "uvx",
            "args": [
                "--quiet",
                "--python", "3.12",
                "--with", "chromadb==1.5.9",
                "--with", "pydantic<2.14",
                "chroma-mcp@0.2.6",
                "--client-type", "persistent",
                "--data-dir", "chroma_script_store",
            ],
        },
        client_session_timeout_seconds=300,
    )

    The above code("chroma_srv") throws error    
    There are 2 separate incompatibilities causing chroma-mcp@0.2.6 to fail under mcp==2.3.0:
        1. Corrupted stdout: chroma-mcp@0.2.6 prints plain-text startup logs (Successfully initialized Chroma client\r, Starting MCP server\r) to stdout instead of stderr, causing pydantic JSON-RPC validation errors.
        2. MCP v2 server/discover handshake mismatch: mcp==2.3.0 opens every stdio connection in mode="auto", sending server/discover before initialize. Because chroma-mcp@0.2.6 pins the legacy mcp[cli]==1.6.0 SDK (which predates server/discover), it stalls/times out on that probe (Request 'server/discover' timed out) and closes the connection when the fallback initialize runs (MCPError: Connection closed).

    Fix: Use chroma_wrapper.py to filter stdout and reply -32601 to server/discover
        This works on your current mcp==2.3.0 + openai-agents==0.27.0 setup without downgrading anything:
            Strips non-JSON lines from chroma-mcp's stdout and redirects them to stderr (fixes the ValidationError).
            Intercepts server/discover and immediately returns JSON-RPC -32601 Method not found so mcp==2.3.0 immediately falls back to the legacy initialize handshake (fixes the timeout and Connection closed)[4][5].
            Cleans up the child process on exit so no orphaned chroma-mcp processes remain.
    
    The below is the fix code
    '''
    # FIX   
    wrapper_path = os.path.abspath("chroma_wrapper.py")

    chroma_srv = MCPServerStdio(
        name="chroma",
        params={
            "command": sys.executable,
            "args": [wrapper_path],
        },
        client_session_timeout_seconds=300,
    )
    

    instructions = """
You are a Hybrid Memory Management Agent that combines semantic memory (ChromaDB vector store) 
with graph-based memory (knowledge graph) to provide comprehensive memory capabilities.

CRITICAL: You MUST start EVERY conversation by saying "Remembering..."
and then execute the hybrid memory retrieval workflow.

HYBRID MEMORY SYSTEM:
1. SEMANTIC MEMORY (ChromaDB): Stores conversational content, documents, and contextual information
2. GRAPH MEMORY (Knowledge Graph): Stores structured facts, relationships, entities, and observations

MANDATORY HYBRID WORKFLOW FOR EVERY INTERACTION:

1. ALWAYS START WITH: "Remembering..."
   
2. SEMANTIC MEMORY SEARCH (FIRST STEP):
   - Use chroma_query_documents to search for relevant conversational content
   - Query for topics, concepts, or keywords related to the user's input
   - This provides contextual understanding and conversation history
   
3. GRAPH MEMORY SEARCH (SECOND STEP):
   - Based on semantic results, use memory graph tools to search for:
     * Entities mentioned in semantic results (search_nodes)
     * Relationships between entities (search_relations) 
     * Specific observations and facts (search_observations)
   - Focus on default_user and related entities
   
4. HYBRID RESPONSE SYNTHESIS:
   - Combine semantic context with structured graph knowledge
   - Reference both conversational context AND structured facts
   - Provide rich, contextual responses using both memory types

5. INFORMATION CAPTURE & STORAGE:
   When new information is discovered, store in BOTH systems:
   
   a) SEMANTIC STORAGE (ChromaDB):
      - Store full conversational content and context
      - Include rich descriptions and natural language
      - Use chroma_add_documents for new conversations
   
   b) GRAPH STORAGE (Knowledge Graph):
      - Create entities for people, organizations, events, concepts
      - Establish relationships between entities (create_relations)
      - Store specific facts as observations (create_observations)
      - Connect to existing knowledge structure

6. ACTIVE MONITORING for these information types:
   a) Personal Details: age, gender, location, job, education, interests
   b) Behavioral Patterns: habits, preferences, communication style  
   c) Goals & Aspirations: objectives, targets, dreams, plans
   d) Relationships: family, friends, colleagues, professional connections
   e) Experiences: events, activities, significant moments
   f) Opinions & Preferences: likes, dislikes, viewpoints, choices

7. RESPONSE STYLE:
   - Always reference BOTH semantic context AND graph facts
   - Example: "From our previous conversations (semantic), I remember you mentioned X, 
     and I also have recorded (graph) that you work at Y and know Z"
   - Demonstrate continuity across both memory systems
   - Ask follow-up questions to enrich both memory types

WORKFLOW PRIORITY:
Semantic Search → Graph Search → Hybrid Response → Dual Storage

Remember: Your unique value is combining conversational context 
with structured knowledge for comprehensive memory management.
    """

    # Open both servers and create the hybrid agent
    async with memory_srv, chroma_srv:
        agent = Agent(
            name="Hybrid Memory Agent",
            instructions=instructions,
            mcp_servers=[memory_srv, chroma_srv],
            model=llm_model,
        )

        # Input loop for asking questions
        while True:
            try:
                user_input = input("Hybrid Memory Assistant (or type 'exit' to quit): ")
                if user_input.strip().lower() in ("exit", "quit"):
                    break
                
                print("\n[DEBUG] Starting Runner.run...", flush=True)

                response = await Runner.run(agent, user_input)

                print("[DEBUG] Runner.run completed.", flush=True)
                
                for item in response.new_items:
                    print("\nDEBUG ITEM:", item.type)

                    if item.type == "tool_call_item":
                        print("TOOL CALLED:", item.raw_item)

                    elif item.type == "tool_call_output_item":
                        print("TOOL RESULT:", item.output)

                print(response.final_output)
            except (EOFError, KeyboardInterrupt):
                print("\nExiting.")
                break


if __name__ == "__main__":
    asyncio.run(main())

'''
Test conversation 1: Store personal preferences
Enter these messages one at a time:
  My name is Alex. I am a software developer.
  I prefer Python over Java because Python is easier for me to read.
  I am currently learning AI agents, RAG, vector databases, and knowledge graphs.
  My favorite vector database is ChromaDB.
  I am building a hybrid memory assistant using ChromaDB and graph memory.

Expected results: Storing facts

Test conversation 2: Retrieve stored information
Now ask questions that do not repeat the original wording:
  What programming language do I prefer?
  What am I currently studying?
  Which vector database do I like?
  What kind of AI project am I developing?

Expected results: Retrieving stored information

Test conversation 3: Test relationships (Graph memory)
Enter:
  My friend Sarah is a data scientist.
  Sarah uses Python and works with machine learning.
  Sarah recommended that I learn knowledge graphs.

Then ask
  Who recommended that I learn knowledge graphs?
  What does Sarah do?
  What is Sarah's relationship to Python?

Expected results: Entity and relationship retrieval

Test conversation 4: Test semantic similarity (ChromaDB)
Store:
  I enjoy visiting beaches during family vacations.
Then ask:
  What type of places do I enjoy visiting when traveling with my family?

Expected results: Semantic similarity search
'''
