## Actions with Model Context Protocol for AI Agents
### Understanding MCP fundamentals for agent development
#### The standardization problem MCP solves
* Figure 3.1 highlights the main challenges developers face when building agent and LLM applications.
  
  <img width="500" height="400" alt="image" src="https://github.com/user-attachments/assets/43507b65-5b67-460d-8af7-900b549fd896" />

#### MCP architecture: Clients, servers, and services
* Figure 3.2 shows the problem of connecting your agent to multiple services and resources.
    * Before MCP, the agent developer would have had to construct these tools and manage the complexity of connecting to APIs, SDKs, and protocols, as well as formatting results
  <img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/95a9bdc3-2514-4327-b6a4-5972f7ae94d0" />

* MCP changed all that by introducing a standard communication protocol and a way to abstract the messy tool implementations from the agent codebase.
  * Now, an agent developer connects to the MCP server that wraps the service they want, and the protocol handles the integration plumbing.
  * The protocol does not eliminate every concern; security and authentication, error handling, server versioning, and server availability are still real things you will manage in production.
  * What MCP removes is the perprovider schema and call-format work that used to dominate tool integration, which is enough to change how agents get built.
  * Figure 3.3 shows the change from heavy internal tool implementations to MCP for common external resources.

  <img width="500" height="450" alt="image" src="https://github.com/user-attachments/assets/4a47fe03-c7ef-44d5-ae61-6768e5641c3e" />

* MCP ecosystem to come in 3 components:
  * the client - is responsible for connecting to the server and using discovery resources to find the tools and other resources it can use.
  * the server - handles client requests and provides access to tools, resources, and services. It processes requests and sends back responses using the standardized JSON-RPC 2.0 protocol.
  * the underlying service the server connects to (db, api, filesystem, SaaS product) - Represents the application or resource, whether for file operations, db queries, web searches, or other AI agents.
    * Using MCP to connect to agents works the same way as using a tool.
    * This approach can work well, but it requires enhanced functionality, you may want to look at protocols like A2A.
    
* Communication between MCP clients and servers uses JSON-RPC 2.0, which ensures that requests and responses are exchanged in a consistent, structured way regardless of the service being accessed.

* Figure 3.4 shows a three-component view of the ecosystem, along with examples of clients and services that can be integrate

  <img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/6d203c65-36a5-4b0d-b572-0388efeb545a" />

#### Core components: Tools, resources, and prompts
  
* MCP itself defines 3 capability primitives that a server can expose to a client:
  * Tools, resources, and prompts are functionally distinct and serve different purposes.
    * Not every MCP client supports all three capability primitives.
    * Tools are for the agent to reach for; resources and prompts are for the user to hand to the agent. 
  * tools (actions the agent can perform),
    * Tools are the actionable capabilities an agent or LLM can invoke to perform external tasks.
    * Primary component of an MCP server that an agent will consume to complete work.
    * Some clients only consume tools, which has led some server authors to wrap prompt-style or resource-style functionality inside a tool so the client can still access it.
    * This is a workaround, not a substitute.
    * Tools are model-controlled.
      * The agent decides during the conversation whether and when to invoke a tool based on what the user asked for.
  * resources (data the agent can read) - represent external databases, files, configurations, or other entities that LLMs/agents may consume.
  * prompts (templates the server provides for common interactions).
    * Function as pre-defined templates that standardize how agents interact with complex workflows or with the specialized tools and resources a server provides.
    * A useful distinction across the 3 primitives is who decides when they get used.
  * Resources and prompts are typically user-controlled or application-controlled.
    * The user explicitly selects a prompt template to run, or the client surfaces available resources as something the user can attach to the conversation.
    * This is the pattern Claude Desktop, Cursor, and other MCP clients use, and it is why the 3 primitives exist as separate categories rather than being merged into one.
    
    <img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/b6c33bbb-e141-4b1e-a474-beb9a3f3fc8a" />

* NOTE In this book, we generally focus on using tools from MCP servers.
  * The OpenAI Agents SDK currently doesn’t support resources and prompts, which is acceptable because tools can take on their role.
  * But if you use another agent framework that supports resources or prompts, consider using those components for their intended purpose

#### MCP deployment patterns for agents
* MCP servers can be deployed in different configurations depending on your agent architecture needs. 
* Figure 3.6 shows the 3 ways an MCP server may be connected to agents or an LLM:
  * Local deployment (STDIO transport) — When MCP servers run on the same machine as your agent, they communicate through standard input/output streams. This approach offers
    * Low latency communication
    * No network overhead
    * Simple process management
    * Ideal for development and single-machine deployments
  * Remote deployment (SSE transport) — When servers run on different machines, communication happens over HTTP using server-sent events (SSE). This enables
    * Distributed agent architectures
    * Shared tool servers across multiple agents
    * Scalable, cloud-native deployments
    * Multitenancy and load balancing
  * Hybrid deployments — Real-world agent systems often combine both patterns:
    *  Local servers for sensitive operations (file access, local databases)
    *  Remote servers for shared services (web search, external APIs)
    *  Agent-to-agent communication through remote MCP servers
      
  <img width="500" height="450" alt="image" src="https://github.com/user-attachments/assets/0950c387-0c30-4f98-8622-082bbfdf73ed" />

  #### MCP powers the functional agent layers
  * Figure 3.7 demonstrates how agents may use MCP through the various layers.

    <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/6f06a084-aaf9-45d6-b339-6e6ce3d48fcc" />

  * Each layer consumes a specific type of capability:
    * The tools and actions layer connects to applications and APIs the agent acts on. Examples include
      * the GitHub MCP server (creating issues, opening pull requests),
      * the Slack MCP server (posting messages, reading channels), and
      * a filesystem server (reading and writing local files).
    * The reasoning and planning layer connects to servers that enhance how the agent thinks through a problem.
      * The sequential thinking server is the canonical example, providing a structured chain-of-thought workflow that the agent can invoke when a task needs explicit planning.
      * Memory-aware reasoning servers and graph-of-thought servers also fit here.
    * The knowledge and memory layer connects to storage and retrieval. Examples include
      * a Postgres MCP server (running queries against a relational database),
      * a vector database server like Qdrant or Turbopuffer (semantic search over embeddings),
      * a Google Drive server (reading documents the user has access to), and
      * memory servers that persist facts across sessions.
    * The evaluation and feedback layer connects to scoring, judging, and human-inthe-loop tools. Examples include
      * LLM-as-judge servers that score agent outputs against rubrics,
      * eval framework servers that run benchmark suites, and
      * approvalrouting servers that pause the agent until a human reviews and confirms a step.

### Getting started with MCP servers
* Claude Desktop is a free tool from Anthropic that you can install on your computer.
  * It provides the same access as the web version and adds local capabilities, including direct support for connecting MCP servers from your machine.

* By 2026, MCP support extends well beyond Claude.
  * ChatGPT, Gemini, and most major IDEs and agent frameworks (Cursor, VS Code, Claude Code, Windsurf, the Vercel AI SDK) all support MCP servers.
  * The patterns you learn here transfer across clients because the protocol is the same.
  * What changes between clients is the configuration surface and the specific capability primitives each one supports.

* Figure 3.8 illustrates how Claude Desktop connects to and consumes MCP servers.
  * Refer to appendix B for instructions on installing and preparing MCP for Claude and for general development; these setups will be used in subsequent code examples.

* Claude can be configured to consume from multiple MCP servers, each with numerous tools.
  * These servers can run locally on the same machine or remotely over HTTP.
  * After a connection to an MCP server is configured, the underlying LLM powering the desktop registers and consumes the tools, prompts, and resources to determine how they can be used.

  <img width="400" height="300" alt="image" src="https://github.com/user-attachments/assets/c0c00540-914a-4e74-9faf-de2f6d7681bb" />

#### Coding up an MCP server for Claude 
* Listing 3.1 shows a simple MCP server that exposes a single get_research_sources tool.
  * We already built this tool in chapter 2, and the code is the same. The difference is that we are now wrapping the tool into an MCP server.

* The @mcp.tool() decorator does the wrapping.
  * When applied to a function, it registers the function’s signature, docstring, and return type annotations into the MCP server’s tool schema.
    * The ```signature``` becomes the parameter list the agent sees.
    * The ```docstring``` becomes the description the agent uses to decide when to call the tool.
    * The ```return type``` tells the agent what shape of result to expect.
  * This is why docstrings matter so much in MCP code.
    * They are not documentation for human readers of the file.
    * They are the prompts the agent reads when picking which tool to use.
    * [01_mcp_server.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/03_code/01_mcp_server.py), [01_complete_mcp_server.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/03_code/01_complete_mcp_server.py)
    <img width="400" height="200" alt="image" src="https://github.com/user-attachments/assets/8f0e2bc4-af92-40a6-ba42-9945ba7cf2f5" />

    
  * We won’t run the code.
    * Instead, we’ll configure it to run from Claude Desktop.
    * To do that, we only need to install the server using the MCP CLI tools shown in listing 3.2.
    * When you run the install command, ensure that you are in the same folder as the Python file or reference it correctly.

    <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/1d295c73-eb4d-4e1e-acb1-1bd2d3ed80b0" />

  * Now open Claude Desktop, or close and reopen it if it is already open.
    * see [ReadMe.md](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/Readme.md) for fix
    * You should now be able to see that the tool is available by opening File > Settings > Developer, as shown in figure 3.9.

    <img width="450" height="350" alt="image" src="https://github.com/user-attachments/assets/4e469cef-5ec8-4e39-af31-331659614d76" />

    <img width="700" height="400" alt="image" src="https://github.com/user-attachments/assets/7fdb3cc2-9932-4912-a912-c04ba8d4d0b8" />
    
  * The screenshot in figure 3.9 shows that the research tools server, which we developed in the Python file (listing 3.1), is running as an MCP server.
    * Once you confirm that the server is running correctly, you can close the settings window, start a new conversation, and enter the text get_research_sources, as shown in figure 3.10.

    <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/fc40718b-47c9-4205-a55f-ea3d391d4587" />

    <img width="500" height="250" alt="image" src="https://github.com/user-attachments/assets/5322690f-fb2a-40be-9e21-c23e846feee7" />

#### Using the MCP inspector
* MCP provides an inspector tool that lets you explore any server, whether remote, local, developed, or downloaded.
  * The inspector is the first thing to reach for when a tool is not working as expected.
  * It connects to your server and shows the live tool list with descriptions, parameters, and return types exactly as the agent sees them.
  * It also lets you call any tool directly with arbitrary arguments to verify the response shape.
  * It surfaces the raw JSON-RPC traffic between client and server so you can see exactly where a call is failing, and
    * it shows initialization errors that would otherwise be invisible when an agent consumes the server.
  * The most common use is to check that your decoratorgenerated schema matches what you intended, especially when the agent fails to pick a tool you know is registered.

* Listing 3.3 shows how to run the inspector on our previous research tools server ``` mcp dev server.py``` or try ```npx @modelcontextprotocol/inspector python  server.py ```

  <img width="550" height="250" alt="image" src="https://github.com/user-attachments/assets/2529cf21-2a0a-4248-b3d0-6281453d8cb9" />

    * Error
      * ```mcp dev server.py```, it opens mcp browser, but when i press connect, it throws ``` "Failed to connect to "uv" Connection closed".```
      * Run by ```npx @modelcontextprotocol/inspector python  server.py ```, it works, open mcp browser and connect it.

* Figure 3.11 shows the MCP inspector after it has connected to the research server.

  <img width="550" height="400" alt="image" src="https://github.com/user-attachments/assets/17b440b9-9b62-4150-abe5-5d282d53f3b3" />

  <img width="900" height="500" alt="image" src="https://github.com/user-attachments/assets/3f376c78-cec7-4d5d-b656-1aab446894e5" />

* The server’s use of STDIO as its transport type.
  * The transport is STDIO because this is a local MCP server, launched as a subprocess that communicates with the client over standard input and output.
  * The choice has nothing to do with running the server with uv.
  * uv is the Python package runner that starts the server process, but the transport (STDIO, HTTP, or SSE) is determined by how the server itself is configured.
  * The same FastMCP server from listing 3.1 can be run with HTTP or SSE transport by changing its startup configuration, and uv works fine for that case too.
 
#### Understanding MCP transport types
* Table 3.1 Differences between STDIO and SSE transports for MCP servers

  | Name | How it works | When you should use it
  | - | - | -
  | STDIO | The client launches the MCP server as a subprocess on the same host and exchanges JSON-RPC 2.0 messages over the process’s stdin/stdout pipes. No networking stack is involved, so the link is lowlatency but strictly one-to-one: only the parent process that spawned the server can talk to it. | ■ Local development or quick CLI experiments where you want to keep everything in a single shell session. <br/> ■ Command-line tools or scripts that spin up a helper MCP server just for the task at hand (e.g., mcp dev my_server.py). <br> ■ Containers that you run interactively (docker run -it …) and communicate with via stdio to avoid opening ports. <br> ■ Simple process-to-process integrations that don’t need remote access, reverse proxies, or multiclient support.
  | SSE | The MCP server runs as an HTTP service. Clients post JSON-RPC requests to /messages, while the server streams responses and notifications back over a long-lived text/event-stream connection (server-sent events), such as /sse. This makes the channel half-duplex (client > server via HTTP POST, server > client via SSE) but fully network addressable and capable of serving many clients concurrently. | ■ Remote or cloud deployments where tools must be reachable over the network or behind a reverse proxy/load balancer.<br> ■ Browser-based or front-end apps that need real-time streaming (token-by-token LLM output) without WebSocket complexity; SSE works through most firewalls and proxies.

#### From desktop to agents: The key differences
  * As we have already seen, tool execution with an LLM application always requires review and approval from a human.
  * In contrast, an agent has the agency to decide which tool to execute and when and how to execute
    
  <img width="657" height="812" alt="image" src="https://github.com/user-attachments/assets/42e9d298-f3ae-4cab-a7dd-607dd879d479" />

#### Using MCP servers for agents

  <img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/30f9c85d-44c1-4922-9b4b-d272d132eeeb" />

* Because the figure shows several MCP communication and deployment forms, table 3.2 summarizes the various deployment and connection scenarios.

  <img width="400" height="150" alt="image" src="https://github.com/user-attachments/assets/0c6fee31-af9b-49ed-87a4-e1e8634fe89d" />

#### Using agents with local MCP servers over STDIO
* Listing 3.4 shows how we can launch an MCP server from the code in listing 3.1.
  * This lets us reuse the tool get_research_sources as an MCP server that runs in a subprocess and is controlled by the agent application.
  * We can use this local hosting pattern, shown in figure 3.12, to load any local server through STDIO from a command-line subprocess, which is how Claude accesses its MCP servers.
  * [02_mcp_agent_stdio_server.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/03_code/02_mcp_agent_stdio_server.py), [02_complete_mcp_agent.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/03_code/02_complete_mcp_agent.py)
  <img width="350" height="400" alt="image" src="https://github.com/user-attachments/assets/a189eb81-0e49-4fb1-890d-95d7151b34b2" />

#### Using local MCP servers over SSE with agents
* You may find that some MCP services don’t run optimally when hosted locally in process, so you may decide to run the MCP server as an HTTP server and connect via SSE.
* Before demonstrating this, we need to run our previous MCP server from the command line.

    <img width="350" height="100" alt="image" src="https://github.com/user-attachments/assets/639f9104-82f4-4dd2-bfdb-d5ada13b3004" />

* This command runs the file as an MCP HTTP server using SSE for transport.
  * We can do this because the FastMCP class in listing 3.1 supports STDIO and SSE.
  * When running the file in process, the server defaults to STDIO, but when run externally through a command, we can set it to SSE.
  * This allows us to keep the MCP server running and lets multiple agents connect.

* The following listing shows the modifications we need to make to our previous example to support this switch to SSE.
  * The only significant change to the code is swapping the server implementation to use SSE and providing a URL to connect to rather than a command.
    
    <img width="350" height="200" alt="image" src="https://github.com/user-attachments/assets/e0e65faf-e4d8-4a5c-869d-9d11a8a8a29e" />

* [03_mcp_agent_sse_server.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/03_code/03_mcp_agent_sse_server.py)

  <img width="700" height="200" alt="image" src="https://github.com/user-attachments/assets/92040973-90cf-4d98-8d8f-439e02b66f33" />

#### Connecting to the standard MCP servers

  <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/428a1d17-9f78-4033-90de-0930fbb9859b" />

* Listing 3.7 shows our previous Python in-process file server upgraded to use the MCP Filesystem server
  * By adding the MCP Filesystem server, we now give the agent access to the script’s folder.
  * This means it can list, open, read, write, delete, and create files in this folder.
  * For this reason, you should generally be careful to isolate the folder you provide to this server.
  * [04_mcp_agent_local_server_files.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/03_code/04_mcp_agent_local_server_files.py)
    
    <img width="450" height="400" alt="image" src="https://github.com/user-attachments/assets/ac3dfccc-30dc-4191-8819-b79dbbce3c09" />

### Building MCP servers for agents
* An agent using self-hosted tools to one that uses an MCP server that wraps and provides the same tools.
  * This will require us to copy the internal tools into another file that wraps them within MCP.
  * Figure 3.14 shows an example time-tracker agent whose role is to track timetravel events, record them, and return a summary of the entire journal when asked.

  <img width="500" height="450" alt="image" src="https://github.com/user-attachments/assets/8ccb64c9-2d51-42f5-b7a6-bb4d3dbaa17f" />

* In the figure, the agent runs in a loop, and within each cycle it captures a time travel event and records information about that event.
  * We can see that the agent accesses the tools internally from its own codebase.
  * The tools are for recording time travel events (record_event tool) and retrieving all the events in the journal by using the load_journal tool.
  * After all the events have been recorded and the loop completes, the agent is asked to generate a summary, which it does by using the load_journal tool and then summarizing and outputting the results.
  * The following listing shows this example agent, complete with tools.
  * [05_time_travel_agent.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/03_code/05_time_travel_agent.py)
    
  <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/21219ea4-0680-42d7-94d0-5a1c7209a040" />

  <img width="400" height="250" alt="image" src="https://github.com/user-attachments/assets/24d830df-f47f-4f93-a7b2-7c740eba678b" />

#### Converting tools to an MCP server
* The MCP SDK tools provide an easy way to convert agent tools to ones hosted on an MCP server.
  * Figure 3.15 shows our updated time-travel-tracker agent configured to consume an MCP server that hosts the journal tools.
  * All we need to do now is split the code into two files: one for the MCP server and the tools, and the other for the agent.
  * [06_time_travel_mcp_server.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/03_code/06_time_travel_mcp_server.py), [06_time_travel_agent_mcp_sse.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/03_code/06_time_travel_agent_mcp_sse.py)
  <img width="350" height="350" alt="image" src="https://github.com/user-attachments/assets/548d0c70-8577-4a5a-819a-bc85b8497624" />

  <img width="400" height="300" alt="image" src="https://github.com/user-attachments/assets/b85dc9bc-c5bb-440a-9b80-a286f4da3158" />

#### Consuming MCP servers locally or remotely
* [06_time_travel_agent_mcp_stdio_sse.pyl_agent_mcp_sse.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/03_code/06_time_travel_agent_mcp_stdio_sse.py)

  <img width="400" height="200" alt="image" src="https://github.com/user-attachments/assets/6cfeb29b-70b9-4b0d-9712-5f92dfa08349" />

  <img width="400" height="200" alt="image" src="https://github.com/user-attachments/assets/a2459e40-0b34-4d6b-a8f3-f1fd9e627810" />

