```mermaid
sequenceDiagram
    autonumber
    actor User as Main Script
    participant Chroma as ChromaDB
    participant Embed as Azure OpenAI<br/>(text-embedding-3-small)
    participant Runner as Agents SDK<br/>(Runner & search_script)
    participant LLM as Azure OpenAI<br/>(gpt-4.1)

    %% ---------------------------------------------------------
    %% Phase 1: Setup, Chunking & Vector Store Indexing
    %% ---------------------------------------------------------
    Note over User, LLM: Phase 1: Startup, Read File, Chunking & ChromaDB Setup

    opt collection.count() == 0
        User->>Chroma: collection.add(ids, documents=docs)
        Chroma->>Embed: Generate embeddings for docs[]
        Embed-->>Chroma: Return document vectors
        Chroma-->>User: Vectors & chunks persisted to disk
    end

    User->>Runner: Instantiate Agent("Script Agent")<br/>with instructions, gpt-4.1 & [search_script]

    %% ---------------------------------------------------------
    %% Phase 2: Sequential Queries & Semantic Search
    %% ---------------------------------------------------------
    Note over User, LLM: Phase 2: Sequential Agent Queries

    loop For Query 1 ("Where does Doc...?") & Query 2 ("What happens at 1:15AM")
        User->>Runner: Runner.run_sync(agent, query)
        Runner->>LLM: Send instructions, search_script schema & query
        LLM-->>Runner: Request tool call or return final answer

        loop While LLM invokes search_script
            Runner->>Chroma: collection.query(query_texts=[query], n_results=3)
            Chroma->>Embed: Generate embedding for search query
            Embed-->>Chroma: Return query vector
            Chroma-->>Runner: Return top_k matching chunks
            Runner->>Runner: Join chunks with "\n\n"
            Runner->>LLM: Return combined passages from search_script
            LLM-->>Runner: Generate final answer (or request another search)
        end

        Runner-->>User: Return result.final_output
    end
```
