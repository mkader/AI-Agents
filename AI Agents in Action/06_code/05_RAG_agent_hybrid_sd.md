```mermaid
sequenceDiagram
    autonumber
    actor User as Main Script
    participant Chroma as ChromaDB
    participant Embed as Azure OpenAI<br/>(text-embedding-3-small)
    participant Runner as Agents SDK<br/>(Runner & Tools)
    participant LLM as Azure OpenAI<br/>(gpt-4.1)

    %% ---------------------------------------------------------
    %% Phase 1: Setup, Chunking & Vector Store Indexing
    %% ---------------------------------------------------------
    Note over User, LLM: Phase 1: Startup, Read File, Chunking & ChromaDB Indexing

    opt collection.count() == 0
        User->>Chroma: collection.add(ids, documents=docs)
        Chroma->>Embed: Generate embeddings for docs[]
        Embed-->>Chroma: Return document vectors
        Chroma-->>User: Vectors & chunks persisted to disk
    end

    User->>Runner: Instantiate Agent("Script Agent")<br/>with instructions, model & 2 function tools

    %% ---------------------------------------------------------
    %% Phase 2: Query Execution & Hybrid Search Loop
    %% ---------------------------------------------------------
    Note over User, LLM: Phase 2: Hybrid Search Query Loop

    loop For each query in queries
        User->>Runner: Runner.run_sync(agent, query)
        Runner->>LLM: Send system instructions, tool schemas & query
        LLM-->>Runner: Return tool call request(s)

        loop While LLM requests tool execution
            alt Tool: search_script_with_vector_similarity(query, top_k)
                Runner->>Chroma: collection.query(query_texts=[query], n_results=top_k)
                Chroma->>Embed: Embed search query
                Embed-->>Chroma: Return query vector
                Chroma-->>Runner: Return top_k semantically similar chunks
                Runner->>Runner: Format chunks with [Reference X] markers
            else Tool: search_script_with_keyword(query, top_k)
                Runner->>Runner: Scan & score in-memory docs[]<br/>(exact phrase + word counts), sort top_k
                Runner->>Runner: Format chunks with [Reference X] markers
            end

            Runner->>LLM: Send formatted tool output(s)
            LLM-->>Runner: Generate grounded answer (or request another tool)
        end

        Runner-->>User: Return result.final_output
        User->>User: Print formatted response
    end
```
