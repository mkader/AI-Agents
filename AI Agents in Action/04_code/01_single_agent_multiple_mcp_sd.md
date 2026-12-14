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
