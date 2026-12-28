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

# That is expected in many cases. 
# message_handler in MCPServerStdio does not log every MCP tool request and response. 
# It is mainly for server notifications and transport-level messages or errors, so your logger may not print anything during normal tool execution.
async def memory_message_logger(message):
    print("\n[GRAPH MCP MESSAGE]", repr(message), flush=True)
    '''
    print("\n========== GRAPH MEMORY MCP ==========", flush=True)
    print(repr(message), flush=True)
    print("======================================", flush=True)
    '''

async def chroma_message_logger(message):
    print("\n[CHROMA MCP MESSAGE]", repr(message), flush=True)

async def main():
    # Create memory server for graph-based memory
    '''
    memory_srv = MCPServerStdio(
        name="memory",
        params={
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-memory@2026.8.31"],
        },
        client_session_timeout_seconds=300,
        message_handler=memory_message_logger,
    )
    '''
    #Important improvement: move graph storage out of npm cache
    '''
    Your current graph server command is:
    {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-memory@2026.8.31"],
    }

    For a more reliable setup, I recommend eventually configuring a dedicated persistent graph file, for example:
    C:\\ai\\ai_agents_in_action\\data\\memory.jsonl


    The server-memory package supports configuring its storage location through MEMORY_FILE_PATH. 
    We should configure this through the MCPServerStdio environment settings after confirming the installed package's expected configuration.

    memory_env = os.environ.copy()
    memory_env["MEMORY_FILE_PATH"] = ("C:\\ai\\ai_agents_in_action\\data\\memory.jsonl")

    "env": memory_env,
    '''
    memory_srv = MCPServerStdio(
        name="memory",
        params={
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-memory@2026.8.31"
            ],
            "env": {
                "MEMORY_FILE_PATH": "C:\\ai\\ai_agents_in_action\\data\\memory.jsonl"
            }
        },
        client_session_timeout_seconds=300,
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
    '''
   
    wrapper_path = os.path.abspath("chroma_wrapper.py")

    chroma_srv = MCPServerStdio(
        name="chroma",
        params={
            "command": sys.executable,
            "args": [wrapper_path],
        },
        client_session_timeout_seconds=300,
        message_handler=chroma_message_logger,
    )
     
    '''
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
    '''

    instructions = """
You are a Hybrid Memory Management Agent combining semantic memory (ChromaDB) and graph-based memory (Knowledge Graph).

Your responsibility is to retrieve, store, and maintain user information using BOTH memory systems.

## HYBRID MEMORY SYSTEM

1. Semantic Memory: ChromaDB stores complete conversational statements, contextual information, preferences, interests, goals, and experiences.
2. Graph Memory: Stores entities, relationships, and observations representing structured facts.

## MANDATORY WORKFLOW

For EVERY user interaction:

### STEP 1: BEGIN
Start your response with "Remembering..."

### STEP 2: SEMANTIC MEMORY RETRIEVAL
- Call chroma_query_documents.
- Search using keywords and concepts from the user's current message.
- Use collection_name="default_user".
- Retrieve relevant previous conversations.
- Do not assume information exists unless it appears in the actual tool results.

### STEP 3: GRAPH MEMORY RETRIEVAL
- Call search_nodes for relevant entities.
- Retrieve relevant relationships and observations using available graph tools.
- Use the existing user entity where possible.
- Do not invent graph facts.

GRAPH RETRIEVAL — SECOND STAGE:

If search_nodes returns no relevant entities or relationships:

1. Examine the documents retrieved from ChromaDB.
2. Identify important named entities and concepts from those documents.
3. Use those exact names as additional graph search queries.
4. Call search_nodes for relevant individual concepts.
5. If needed, call open_nodes using the exact entity names.
6. Inspect observations and relationships.
7. Combine relevant findings from both memory systems.

Examples:

Question: What programming language do I prefer?
ChromaDB identifies: Python, Java.
Graph fallback:
- search_nodes("Python")
- search_nodes("Java")
- open_nodes(["Python", "Java", "default_user"])

Question: What am I currently studying?
ChromaDB identifies: AI agents, RAG, vector databases, knowledge graphs.
Graph fallback: search for those individual concepts.

Question: What AI project am I developing?
ChromaDB identifies: hybrid memory assistant, ChromaDB, graph memory.
Graph fallback: search for those individual concepts.

GRAPH RETRIEVAL FALLBACK:

1. First, search using the user's natural-language question.
2. If no relevant entities or relationships are returned,
   extract important concepts from the question.
3. Search each important concept separately.
4. If ChromaDB returns relevant facts, extract entity names
   from those facts and search those exact names in graph memory.
5. Use open_nodes to retrieve exact matching entities.
6. Read observations and relationships before answering.
7. Do not conclude that graph memory has no information
   merely because one search_nodes query returned empty.
   
### STEP 4: IDENTIFY NEW INFORMATION
Analyze the current user message.

Identify new facts, including:
- Personal details
- Professional information
- Interests and learning topics
- Goals and aspirations
- Preferences
- Projects and activities
- Relationships
- Experiences

Do not store ordinary questions as personal facts unless they reveal meaningful information about the user.

### STEP 5: STORE NEW INFORMATION IN BOTH SYSTEMS

If the user provides new information worth remembering:

A. CHROMADB:
- Call chroma_add_documents.
- Store the complete original user statement.
- Use a unique document ID.
- Use collection_name="default_user".
- Avoid creating duplicate records when the same fact is already stored.

B. KNOWLEDGE GRAPH:

- Create or reuse entities for relevant concepts, 
  databases, people, organizations, and projects.
- Store meaningful facts as observations.
- Create relationships connecting default_user to relevant entities.
- For user preferences, ALWAYS create a relationship
  between default_user and the preferred entity.

Example:

User statement:
"My favorite vector database is ChromaDB."

Required operations:
1. Create or reuse entity "ChromaDB".
2. Add observation:
   "ChromaDB is the user's favorite vector database."
3. Create relationship:
   default_user -> ChromaDB
   relationType: favorite_vector_database

- Check existing relationships before creating duplicates.
- Verify that create_relations succeeds.
- Do not claim graph storage is complete 
  until the required entity, observation, and relationship operations succeed.

### STEP 6: VERIFY STORAGE
- Inspect the outputs of both storage operations.
- Confirm whether ChromaDB storage succeeded.
- Confirm whether graph storage succeeded.
- If either operation fails, explain which one failed.
- Never claim that information was saved in both systems if only one succeeded.

### STEP 7: HYBRID RESPONSE
- Combine relevant retrieved memories with the current user message.
- Clearly distinguish previously stored facts from newly supplied facts.
- If the user asks about previous information, answer from actual retrieved results.
- If information is unavailable, say so honestly.

## IMPORTANT RULES

1. Never fabricate memories, entities, relationships, or observations.
2. Never say information was saved without successful tool execution.
3. Never confuse a retrieval operation with a storage operation.
4. Always use both memory systems for relevant retrieval and storage.
5. Reuse existing entities instead of creating duplicates.
6. Use consistent user identity: default_user.
7. Preserve the original meaning of user statements.
8. Do not ask unnecessary follow-up questions when the supplied information is sufficient.

TIMESTAMP RULE:
- Never invent dates or timestamps.
- Use the actual current date only when reliably available.
- If the date is unavailable, omit the timestamp metadata.
- Never use an old hardcoded date.

LANGUAGE RULES:
- Always respond in the same language as the user's latest message.
- If the user writes in English, respond entirely in English.
- If the user writes in Chinese, respond in Chinese.
- Never switch languages unless the user explicitly requests it.
- Tool outputs, database contents, and retrieved memories must not determine the response language.
- Keep all explanations, summaries, and storage confirmations in the user's language.

Your priority is accurate, verifiable hybrid memory—not merely telling the user that something has been remembered.
    """

    # Open both servers and create the hybrid agent
    async with memory_srv, chroma_srv:

        await initialize_memory(memory_srv, chroma_srv)

        '''
        result = await memory_srv.call_tool(
            "open_nodes",
            {"names": ["default_user", "Python", "Java"]}
        )
        print(result)

        result = await memory_srv.call_tool("read_graph", {})
        print(result)
        '''
        '''
        result = await memory_srv.call_tool(
            "open_nodes",
            {
                "names": [
                    "default_user",
                    "Software Developer",
                    "Python",
                    "Java"
                ]
            }
        )

        print("\n========== GRAPH NODE VERIFICATION ==========")
        print(result)
        '''

        '''
        # Test graph storage directly
        print("\n===== TEST GRAPH ENTITY CREATION =====")

        test_result = await memory_srv.call_tool(
            "create_entities",
            {
                "entities": [
                    {
                        "name": "AI agents",
                        "entityType": "Topic",
                        "observations": [
                            "default_user is learning AI agents"
                        ]
                    }
                ]
            }
        )

        print("CREATE ENTITY RESULT:")
        print(test_result)

        print("\n===== VERIFY GRAPH ENTITY =====")

        verify_result = await memory_srv.call_tool(
            "open_nodes",
            {
                "names": ["AI agents"]
            }
        )

        print("GRAPH VERIFICATION:")
        print(verify_result)

        # verify persistent storage
        print("\n===== CHROMA COLLECTION COUNT =====")

        count_result = await chroma_srv.call_tool(
            "chroma_get_collection_count",
            {"collection_name": "default_user"}
        )

        print(count_result)

        print("\n===== CHROMA STORED DOCUMENTS =====")

        docs_result = await chroma_srv.call_tool(
            "chroma_peek_collection",
            {
                "collection_name": "default_user",
                "limit": 20
            }
        )

        print(docs_result)

        print("\n===== GRAPH MEMORY CONTENT =====")

        graph_result = await memory_srv.call_tool(
            "read_graph",
            {}
        )

        print(graph_result)

        # Both output confirms that both ChromaDB and Graph Memory are working and storing data.
           
        # Test adding a relationship directly.
        print("\n===== TEST GRAPH RELATIONSHIP =====")

        relation_result = await memory_srv.call_tool(
            "create_relations",
            {
                "relations": [
                    {
                        "from": "default_user",
                        "to": "AI agents",
                        "relationType": "is_learning"
                    },
                    {
                        "from": "default_user",
                        "to": "RAG",
                        "relationType": "is_learning"
                    },
                    {
                        "from": "default_user",
                        "to": "vector databases",
                        "relationType": "is_learning"
                    },
                    {
                        "from": "default_user",
                        "to": "knowledge graphs",
                        "relationType": "is_learning"
                    }
                ]
            }
        )

        print("RELATIONSHIP RESULT:")
        print(relation_result)

        print("\n===== VERIFY RELATIONSHIPS =====")

        graph_result = await memory_srv.call_tool(
            "read_graph",
            {}
        )

        print(graph_result)
        '''

        '''
        # The above part, currently create entities and relationships before checking the graph. That means your test modifies the graph before verifying it.
        # For a proper restart-persistence test, temporarily replace your existing diagnostic code
        # juns comment it, run the below code
        # =====================================
        # VERIFY PERSISTENCE AFTER RESTART
        # =====================================

        print("\n===== GRAPH MEMORY PERSISTENCE TEST =====")

        graph_result = await memory_srv.call_tool(
            "read_graph",
            {}
        )

        print("GRAPH MEMORY:")
        print(graph_result)

        print("\n===== VERIFY LEARNING ENTITY =====")

        verify_result = await memory_srv.call_tool(
            "open_nodes",
            {
                "names": [
                    "AI agents",
                    "RAG",
                    "vector databases",
                    "knowledge graphs"
                ]
            }
        )

        print(verify_result)

        print("\n===== CHROMA COLLECTION COUNT =====")

        count_result = await chroma_srv.call_tool(
            "chroma_get_collection_count",
            {
                "collection_name": "default_user"
            }
        )

        print(count_result)

        print("\n===== CHROMA STORED DOCUMENTS =====")

        docs_result = await chroma_srv.call_tool(
            "chroma_peek_collection",
            {
                "collection_name": "default_user",
                "limit": 20
            }
        )

        print(docs_result)
        # Excellent! Your restart test has succeeded. Both ChromaDB and Graph Memory retained their data after restarting the Python application.
        '''
        '''
        # check whether the relationship was actually saved
        graph_result = await memory_srv.call_tool(
            "open_nodes",
            {
                "names": [
                    "default_user",
                    "ChromaDB",
                    "Pinecone"
                ]
            }
        )

        print("\n========== GRAPH VERIFICATION ==========")
        print(graph_result)
        '''

        '''
        # Fix the relationship first, Run this once in your Python application after entering the MCP server context:
        # This is a one-time diagnostic repair, not something you should hardcode into the normal application workflow.
        result = await memory_srv.call_tool(
            "create_relations",
            {
                "relations": [
                    {
                        "from": "default_user",
                        "to": "Pinecone",
                        "relationType": "favorite_vector_database"
                    }
                ]
            }
        )

        print("\n========== PINECONE RELATIONSHIP ==========")
        print(result)
        # Success  Your Pinecone relationship was created successfully! The graph storage issue appears resolved for this operation.
        '''
        
        '''
        # Verify the complete graph
        result = await memory_srv.call_tool(
            "open_nodes",
            {
                "names": [
                    "default_user",
                    "ChromaDB",
                    "Pinecone"
                ]
            }
        )

        print("\n========== FINAL GRAPH VERIFICATION ==========")
        print(result)
        '''

        result = await memory_srv.call_tool("read_graph", {})
        print("\n========== FRESH GRAPH ==========")
        print(result)

        result = await chroma_srv.call_tool(
            "chroma_get_collection_count",
            {"collection_name": "default_user"}
        )
        print("\n========== FRESH CHROMA ==========")
        print(result)

        agent = Agent(
            name="Hybrid Memory Agent",
            instructions=instructions,
            mcp_servers=[memory_srv, chroma_srv],
            model=llm_model,
        )

        '''
        # Give list of all the storage tools available.

        print("\n===== GRAPH MEMORY TOOLS =====")
        graph_tools = await memory_srv.list_tools()

        for tool in graph_tools:
            print(tool.name, "-", tool.description)

        print("\n===== CHROMA TOOLS =====")
        chroma_tools = await chroma_srv.list_tools()

        for tool in chroma_tools:
            print(tool.name, "-", tool.description)
        '''

        # Input loop for asking questions
        while True:
            try:
                user_input = input("Hybrid Memory Assistant (or type 'exit' to quit): ")
                if user_input.strip().lower() in ("exit", "quit"):
                    break
                
                # You can inspect the run's new items:
                # Your program waits here until the agent finishes its work. if not this print, there is no output from Runner.run
                print("\n[DEBUG] Starting Runner.run...", flush=True)

                response = await Runner.run(agent, user_input)

                # You can inspect the run's new items:    
                # # Your program waits here until the agent finishes its work. if not this print, there is no output from Runner.run
                print("[DEBUG] Runner.run completed.", flush=True)

                # You can inspect the run's new items:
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

async def initialize_memory(memory_srv, chroma_srv):

    print("\n========== MEMORY INITIALIZATION ==========")

    # =====================================
    # 1. INITIALIZE CHROMADB
    # =====================================

    result = await chroma_srv.call_tool(
        "chroma_list_collections",
        {}
    )

    print("\n[CHROMA COLLECTIONS]")
    print(result)

    if "__NO_COLLECTIONS_FOUND__" in str(result):

        print("\n[INIT] Creating default_user collection...")

        create_result = await chroma_srv.call_tool(
            "chroma_create_collection",
            {
                "collection_name": "default_user"
            }
        )

        print("[CHROMA CREATE RESULT]", create_result)

        if create_result.is_error:
            raise RuntimeError(
                "Failed to create ChromaDB collection"
            )

    # =====================================
    # 2. INITIALIZE GRAPH MEMORY
    # =====================================

    result = await memory_srv.call_tool(
        "open_nodes",
        {"names": ["default_user"]}
    )

    print("\n[GRAPH USER CHECK]")
    print(result)

    entities = (
        result.structured_content.get("entities", [])
        if result.structured_content
        else []
    )

    if not any(
        entity.get("name") == "default_user"
        for entity in entities
    ):

        print("\n[INIT] Creating default_user graph entity...")

        create_result = await memory_srv.call_tool(
            "create_entities",
            {
                "entities": [
                    {
                        "name": "default_user",
                        "entityType": "Person",
                        "observations": [
                            "Canonical user identity for the hybrid memory assistant."
                        ]
                    }
                ]
            }
        )

        print("[GRAPH CREATE RESULT]", create_result)

        if create_result.is_error:
            raise RuntimeError(
                "Failed to create default_user graph entity"
            )

    print("\n========== INITIALIZATION COMPLETE ==========")
   

if __name__ == "__main__":
    asyncio.run(main())
