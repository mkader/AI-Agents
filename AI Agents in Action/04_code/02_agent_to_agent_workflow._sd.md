 ```mermaid
 sequenceDiagram
     autonumber
     participant Main as agent.py / main()
     participant Research as Research Agent
     participant Thinking as Thinking Agent
     participant Filesystem as Filesystem Agent
     participant Azure as Azure OpenAI
     participant ResearchMCP as Research Tools MCP
     participant ThinkingMCP as Sequential Thinking MCP
     participant FilesystemMCP as Filesystem MCP
 
     Main->>ResearchMCP: Start server.py via mcp run
     Main->>ThinkingMCP: Start sequential-thinking via npx
     Main->>FilesystemMCP: Start filesystem via npx (SANDBOX)
     Main->>Main: Create agents and connect MCP servers
     Main->>Research: Runner.run(goal)
     Research->>Azure: Generate response using research instructions
     Azure-->>Research: Response or tool request
     opt Research tool requested
         Research->>ResearchMCP: Execute requested tool
         ResearchMCP-->>Research: Tool result
         Research->>Azure: Continue with tool result
         Azure-->>Research: Final research output
     end
     Research-->>Main: result.final_output
 
     Main->>Thinking: Runner.run(research output)
     Thinking->>Azure: Generate response using planning instructions
     Azure-->>Thinking: Response or tool request
     opt Sequential-thinking tool requested
         Thinking->>ThinkingMCP: Execute requested tool
         ThinkingMCP-->>Thinking: Tool result
         Thinking->>Azure: Continue with tool result
         Azure-->>Thinking: Final plan
     end
     Thinking-->>Main: result.final_output
 
     Main->>Filesystem: Runner.run(plan)
     Filesystem->>Azure: Generate response using file-writing instructions
     Azure-->>Filesystem: Response or tool request
     opt Filesystem tool requested
         Filesystem->>FilesystemMCP: Write research plan in SANDBOX
         FilesystemMCP-->>Filesystem: Tool result
         Filesystem->>Azure: Continue with tool result
         Azure-->>Filesystem: Final response
     end
     Filesystem-->>Main: result.final_output
     Main->>Main: Print final response
 ```
