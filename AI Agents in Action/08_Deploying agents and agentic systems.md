* Keep in mind that there are numerous agent frameworks and platforms you can use to develop and deploy your agents
  * choose an appropriate deployment strategy for your agent, containerize it, orchestrate multiple agents, and understand the basics of securing and operating them in production.

## Strategies for consuming agents
* Simple toy examples that put agent concepts into practice.
  * But most of these examples omitted how such agents could be consumed or deployed.
  * How we consume agents may often dictate how we deploy them, whether they are embedded in an application or deployed as a separate microservice.

* Figure 8.1 shows three common patterns for consuming and deploying agents.
  * They may be embedded in the same application code, hosted as microservices and accessed through an API in more sophisticated.
  * In more sophisticated patterns, agents are either consumed as a tool by other agents over MCP or through A2A.

  <img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/37e2d139-968f-449a-ab23-b6b75ee34b4c" />

* Browser-side agent deployment runs into 3 issues
  * API keys placed in client-side code are extractable
  * CORS policies block direct browser calls to many LLM and tool endpoints by default, which means either configuring CORS on the backend service or routing through a server-side proxy.
  * Rate limits applied per API key behave differently when many browsers share one key (one user can exhaust the quota for everyone) versus when each browser has its own key (which reintroduces the key-exposure problem).

* Embedding works best for applications where the agent is a thin layer over a backend that holds the credentials, handles CORS, and manages rate limiting on the server side.
  * For anything customer-facing with cost or security implications, the agent belongs in a backend service that the browser calls through your own authenticated API.

* Long running and multi-agent systems are also poor fits for the embed pattern because they need a strong separation of concerns that browser execution makes hard.

* Table 8.1 highlights each of the patterns from the figure and breaks down the strengths of each.

  | Pattern | Pros | Cons
  | - | - | -
  | Web application, agent embedded | ■ Simple and self-contained <br> ■ Agent runs in the browser <br> ■ Real-time, quick responses |  ■ Agent prompts may be exposed. <br> ■ Long-running agents <br> ■ RAG agents handling multiple raw
  documents
  | Web application, agent service backend | ■ Separation of concerns <br> ■ Long-running agents <br> ■ RAG agents (document handling) | ■ Real-time, quick responses <br> ■ Requires streaming support 
  | Microservice agent container, API, MCP, A2A | ■ Long-running agents <br> ■ RAG agents <br> ■ Agents are self-contained. | ■ No front end

### Embedding real-time voice agents into web applications
* Responsive real-time voice agents are well suited to being embedded directly into the client-side JavaScript of a browser application.
  * Because these interactions are real time, we want the agent system optimized to respond quickly to user changes and therefore avoid high latency.
  * This typically means keeping the agents’ tools optimized and not relying on heavy backend processing.
  * Develop web-based agents using JS instead of python

* Listing 8.1 is a vibe-coded, single-file, client-only example.
  * It uses the OpenAI Agents SDK Realtime package in the browser, asks for the microphone, and gives you a minimal chat UI.
  * It’s adapted from the official Voice Agents quickstart/build guides using GPT-5.
  * The only part we need to focus on is the agent settings and instructions (generic modify for your fit).

  <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/9809e76d-e367-4b47-ad3e-bd0b275351fe" />

* Before you start talking, you will need to generate an ephemeral (short-lived) key using your OpenAI key.
  * Instructions for creating this key using curl or PowerShell are at the bottom of the interface.
  * Use the instructions to generate the key. Paste it into the marked text box, and click Connect mic to begin.

  <img width="500" height="400" alt="image" src="https://github.com/user-attachments/assets/e44c4b2a-19a3-4193-990f-1a0c8441192f" />

* a chat textbox is visible, and you can enter text that way, but the interface is entirely voice-activated.
  * That means that while the application is open and connected, the agent will listen and respond to everything.
  * The agent does not have access to tools or MCP servers, so it can’t do much.

  <img width="700" height="450" alt="image" src="https://github.com/user-attachments/assets/add85757-c2ab-4ebc-94e0-4d6d5399be49" />

* OpenAI Agents SDK (RealtimeAgent and RealtimeSession) 01_embedded_agent_speech_openai.html - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/08_code/01_embedded_agent_speech_openai.html)

##### Using Azure Open AI Native WebRTC OR RealtimeSession Agent
  ```
  Azure OpenAI Realtime (gpt-realtime-2.1-mini)
  
  Files
  - azure-realtime.html: converted version of the supplied HTML; the original CSS and layout are retained.
  - azure-realtime-server.mjs: Express backend that creates a short-lived Azure Realtime client secret.
  
  Setup
  1. Create a folder with this structure:
     project/
       server.mjs
       .env
       public/index.html
  2. Copy azure-realtime-server.mjs to project/server.mjs.
  3. Copy azure-realtime.html to project/public/index.html.
  4. Create .env with:
     AZURE_OPENAI_ENDPOINT=https://YOUR-RESOURCE.openai.azure.com
     AZURE_OPENAI_API_KEY=YOUR_AZURE_API_KEY
     AZURE_OPENAI_DEPLOYMENT=gpt-realtime-2.1-mini
     PORT=3000
     Note: AZURE_OPENAI_DEPLOYMENT must be your exact Azure deployment name. It can differ from the model name.
  5. Run: npm init -y && npm install express dotenv
  6. Set package.json to include \"type\": \"module\"
  7. Run: node server.mjs
  8. Open http://localhost:3000. For the static file route to work, ensure it is at public/index.html.
  
  Security
  - Do not put the Azure API key in browser code.
  - Protect the token endpoint with your application's authentication and rate limiting before production use.
  - Use HTTPS outside localhost.  
  ```

* To convert your existing JavaScript from the OpenAI Agents Realtime SDK to Azure OpenAI Realtime API using gpt-realtime-2.1-mini, you need to change the connection architecture.
  * The important differences are:
    1. Use your Azure OpenAI endpoint instead of the OpenAI endpoint.
    2. Use your Azure deployment name (gpt-realtime-2.1-mini, assuming that is the deployment name).
    3. Authenticate using an Azure-issued ephemeral client secret.
    4. Connect using WebRTC.
    5. Use the Azure Realtime API for audio, transcription, text messages, and interruption.
    6. You no longer need RealtimeAgent or RealtimeSession from @openai/agents-realtime
  * Backend – Node.js (server.js), This backend creates the ephemeral token. It keeps your Azure API key out of the browser.
  * Frontend – Replace your existing script, it uses native browser WebRTC instead of the OpenAI Agents SDK. It supports:
    - Microphone input and automatic speech detection.
    - AI voice responses through speakers.
    - Text chat.
    - Conversation history.
    - Stop/interruption.
    - Connect and disconnect.
    - Azure deployment selection and voice selection.
  * index.html calls server.mjs using JavaScript's fetch() function over HTTP.
    * You do not import server.mjs into HTML. Instead, Node.js runs the server, and the browser sends an HTTP request to it.
  
  <img width="500" height="250" alt="image" src="https://github.com/user-attachments/assets/d45598f6-aed1-4439-9641-5a5e639b102f" />

  | Feature	  | 01_embedded_agent_speech_openai.html	| Proposed Azure version(01_embedded_agent_speech_openai.html) | Purpose
  | - | - | - | -
  | Agent	| RealtimeAgent	| No Agent object | manages the assistant.
  | Session	| RealtimeSession	| RTCPeerConnection | manages the voice conversation.
  | MCP connection	| MCPServerStreamableHttp	| Azure native MCP configuration | connects the agent to your MCP server.
  | Tool execution	| Agents SDK	| Azure Realtime service
  | Audio transport	| Managed by Agents SDK | Native WebRTC
  | Token | Pasted ephemeral key	| Backend-generated Azure token

* Can we use RealtimeAgent with Azure OpenAI?
  * Yes. The Agents SDK supports Azure OpenAI Realtime connections. We can preserve the structure of your original file:
    1. server.js generates an Azure ephemeral client token.
    2. index_mcp_openai.html creates a RealtimeAgent.
    3. The agent connects to the Azure Realtime deployment using RealtimeSession.
    4. The session connects to your MCP server.
    5. The Agent SDK manages the agent's tools and conversation.

* There is one important distinction: we need to decide whether MCP is managed by the Agents SDK (MCPServerStreamableHttp) or configured as a native Azure Realtime MCP tool.
  * These are two different integration approaches.

* My recommendation
  * Keep your original Agent-based design. It makes sense if you want to continue using the Agents SDK and its agent/tool abstractions.
  * I would update server.js to generate the Azure token and connection details, and update 01_embedded_agent_speech_aoai_webnative.html to use RealtimeAgent and RealtimeSession with Azure credentials.

*  In short: I removed the Agent because I chose the simpler native WebRTC approach, not because Azure requires us to remove it.

* Native WebRTC 01_embedded_agent_speech_aoai_webnative.html - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/08_code/01_embedded_agent_speech_aoai_webnative.html)

* Another version of the application (01_embedded_agent_speech_mcp.html) is provided in the chapter source folder.
  * It demonstrates providing the agent with an MCP server.
  * You can use any remote MCP server, even one that requires authentication, because the interface provides an option to supply an access token.

