```mermaid
sequenceDiagram
    autonumber
    actor User
    participant App as Python App<br/>(main / Agent / Runner)
    participant LLM as Azure OpenAI<br/>(gpt-4.1)
    participant MemMCP as memory_srv<br/>(server-memory MCP)
    participant Wrapper as chroma_srv<br/>(chroma_wrapper.py)
    participant ChromaMCP as chroma-mcp@0.2.6<br/>(ChromaDB)

    %% ==========================================
    %% PHASE 1: STARTUP & MCP HANDSHAKE
    %% ==========================================
    rect rgb(240, 248, 255)
        Note over App, ChromaMCP: Phase 1: Initialization & MCP Handshake (async with memory_srv, chroma_srv)

        App->>MemMCP: Spawn via npx (@modelcontextprotocol/server-memory)
        App->>MemMCP: MCP Handshake (server/discover / initialize) & tools/list
        MemMCP-->>App: Graph tools registered

        App->>Wrapper: Spawn via sys.executable (chroma_wrapper.py)
        Wrapper->>ChromaMCP: Spawn child process (uvx chroma-mcp@0.2.6)
        ChromaMCP-->>Wrapper: Plain-text startup logs on stdout
        Wrapper-->>Wrapper: Filter non-JSON stdout -> redirect to stderr

        App->>Wrapper: MCP v2 probe: server/discover
        Wrapper-->>App: Intercept & return JSON-RPC -32601 (Method not found)
        Note right of Wrapper: Forces mcp==2.3.0 fallback<br/>to legacy handshake
        App->>Wrapper: Fallback: initialize request
        Wrapper->>ChromaMCP: Forward initialize
        ChromaMCP-->>Wrapper: initialize result
        Wrapper-->>App: initialize result
        App->>Wrapper: tools/list
        Wrapper->>ChromaMCP: Forward tools/list
        ChromaMCP-->>Wrapper: Chroma tools registered
        Wrapper-->>App: Chroma tools registered

        App->>App: Create Agent(instructions, mcp_servers=[memory_srv, chroma_srv], model=gpt-4.1)
    end

    %% ==========================================
    %% PHASE 2: INTERACTION & HYBRID WORKFLOW
    %% ==========================================
    loop While user_input not in ('exit', 'quit')
        User->>App: Enter user_input
        App->>App: Runner.run(agent, user_input)

        %% Step 1 & 2: Semantic Search
        rect rgb(245, 255, 245)
            Note over App, ChromaMCP: Step 1 & 2: Semantic Memory Search (ChromaDB)
            App->>LLM: Send instructions + tools + user_input
            LLM-->>App: Tool Call: chroma_query_documents(query)
            App->>Wrapper: JSON-RPC tools/call (chroma_query_documents)
            Wrapper->>ChromaMCP: Forward tool call
            ChromaMCP-->>Wrapper: Matching conversational context
            Wrapper-->>App: Tool result
            App->>LLM: Return semantic search results
        end

        %% Step 3: Graph Search
        rect rgb(255, 250, 240)
            Note over App, MemMCP: Step 3: Graph Memory Search (Knowledge Graph)
            LLM-->>App: Tool Calls: search_nodes / search_relations / search_observations
            App->>MemMCP: JSON-RPC tools/call (graph search)
            MemMCP-->>App: Entities, relationships & observations
            App->>LLM: Return graph search results
        end

        %% Step 4: Dual Storage (Conditional)
        opt New information discovered (Personal details, goals, relationships, etc.)
            rect rgb(253, 245, 255)
                Note over App, ChromaMCP: Step 4: Dual Storage (Semantic + Graph)
                LLM-->>App: Tool Call: chroma_add_documents(...)
                App->>Wrapper: Forward chroma_add_documents
                Wrapper->>ChromaMCP: Store conversational context
                ChromaMCP-->>Wrapper: Storage confirmation
                Wrapper-->>App: Tool result
                App->>LLM: Return Chroma storage result

                LLM-->>App: Tool Calls: create entities / create_relations / create_observations
                App->>MemMCP: Forward graph write calls
                MemMCP-->>App: Graph update confirmation
                App->>LLM: Return Graph storage result
            end
        end

        %% Step 5: Synthesis & Output
        LLM-->>App: Final response ("Remembering..." + semantic & graph synthesis)
        App->>App: Iterate response.new_items (print tool_call_item & tool_call_output_item)
        App-->>User: Print response.final_output
    end

    %% ==========================================
    %% PHASE 3: SHUTDOWN
    %% ==========================================
    rect rgb(255, 240, 240)
        Note over User, ChromaMCP: Phase 3: Exit & Cleanup
        User->>App: "exit" / "quit" / Ctrl+C
        App->>MemMCP: Close stdio & terminate process
        App->>Wrapper: Close stdio & terminate wrapper
        Wrapper->>ChromaMCP: Terminate child chroma-mcp process (no orphans)
    end
```
