```mermaid
 sequenceDiagram
     autonumber
     participant Main as agent.py / main()
     participant Runner as Agents SDK Runner
     participant Azure as Azure OpenAI
     participant ResearchMCP as Research Tools MCP
     participant ThinkingMCP as Sequential Thinking MCP
     participant FilesystemMCP as Filesystem MCP
 
     Main->>ResearchMCP: Start server.py via mcp run
     Main->>ThinkingMCP: Start sequential-thinking via npx
     Main->>FilesystemMCP: Start filesystem via npx (SANDBOX)
     Main->>Main: Create one Assistant with instructions,<br/>Azure model, and all three MCP servers
 
     Main->>Runner: Runner.run(Assistant, research goal)
     loop Model-driven tool calls following Assistant instructions
         Runner->>Azure: Send goal, instructions, and available tools
         alt Research step
             Azure-->>Runner: Request research tool
             Runner->>ResearchMCP: Execute research tool
             ResearchMCP-->>Runner: Research result
         else Planning step
             Azure-->>Runner: Request sequential-thinking tool
             Runner->>ThinkingMCP: Plan research
             ThinkingMCP-->>Runner: Planning result
         else Write plan step
             Azure-->>Runner: Request filesystem tool
             Runner->>FilesystemMCP: Write plan as a text file in SANDBOX
             FilesystemMCP-->>Runner: File operation result
         end
     end
     Azure-->>Runner: Final response
     Runner-->>Main: result.final_output
     Main->>Main: Print final response
 ```

 ```mermaid
sequenceDiagram
    autonumber
    actor User as Main Script (asyncio)
    participant Runner as Agents SDK (Runner & Agent)
    participant LLM as Azure OpenAI (AsyncAzureOpenAI)
    participant Research as MCP: Research Tools<br/>(mcp_server.py)
    participant Thinking as MCP: sequential-thinking<br/>(npx)
    participant FS as MCP: filesystem<br/>(npx / SANDBOX)

    %% Start MCP Servers
    User->>+Research: MCP initialize
    Research-->>User: session ready
    User->>+Thinking: MCP initialize
    Thinking-->>User: session ready
    User->>+FS: MCP initialize
    FS-->>User: session ready

    %% Agent Setup & Run
    User->>+Runner: Runner.run(agent, goal)

    %% Tool Discovery
    par Discover MCP Tools
        Runner->>Research: list_tools()
        Research-->>Runner: research tool schemas
    and
        Runner->>Thinking: list_tools()
        Thinking-->>Runner: sequential-thinking tool schemas
    and
        Runner->>FS: list_tools()
        FS-->>Runner: filesystem tool schemas
    end

    %% Step 1: Research Tools
    Runner->>LLM: Chat Completions (instructions + goal + all tool schemas)
    LLM-->>Runner: Tool call(s) -> Research Tools
    Runner->>Research: call_tool(...)
    Research-->>Runner: research sources
    
    %% Step 2: Sequential Thinking
    Runner->>LLM: Chat Completions (+ research tool outputs)
    loop Planning Steps
        LLM-->>Runner: Tool call -> sequentialthinking
        Runner->>Thinking: call_tool(...)
        Thinking-->>Runner: thought / step response
        Runner->>LLM: Chat Completions (+ thought output)
    end

    %% Step 3: Filesystem Write
    LLM-->>Runner: Tool call -> write_file (save plan to SANDBOX)
    Runner->>FS: call_tool(...)
    FS-->>Runner: file written confirmation

    %% Final Output
    Runner->>LLM: Chat Completions (+ file write output)
    LLM-->>Runner: Final response (text summary)
    Runner-->>-User: return result

    Note over User: print(result.final_output)

    %% Shutdown
    User->>+FS: __aexit__() -> close session & terminate
    User->>+Thinking: __aexit__() -> close session & terminate
    User->>+Research: __aexit__() -> close session & terminate
```
