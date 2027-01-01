### Run the html Page
* server.mjs: Express backend that creates a short-lived Azure Realtime client secret (ephemeral token). It keeps your Azure API key out of the browser.
* Setup
  1. Create a folder with this structure:
     project/
       server.mjs
       .env
       public/index.html
  4. .env with:
     AZURE_OPENAI_ENDPOINT=https://YOUR-RESOURCE.openai.azure.com
     AZURE_OPENAI_API_KEY=YOUR_AZURE_API_KEY
     AZURE_OPENAI_DEPLOYMENT=gpt-realtime-2.1-mini
     PORT=3000
  5. Run: npm init -y && npm install express dotenv
  6. Set package.json to include \"type\": \"module\"
  7. Run: node server.mjs
  8. Open http://localhost:3000. For the static file route to work, ensure it is at public/index.html.

### Security
- Do not put the Azure API key in browser code.
- Protect the token endpoint with your application's authentication and rate limiting before production use.
- Use HTTPS outside localhost.  

### Compare RealtimeAgent AND Native WebRTC Approach
* From OpenAI Agents Realtime SDK (```01_embedded_agent_speech_openai.html```)/Azure OpenAI (```01_embedded_agent_speech_aoai.html```)
* To Azure OpenAI Native WebRTC ``` 01_embedded_agent_speech_aoai_native_WebRTC.html ```
  * The important differences are:
    1. Authenticate using an Azure-issued ephemeral client secret.
    2. Connect using WebRTC.
    3. Use the Azure Realtime API for audio, transcription, text messages, and interruption.
    4. You no longer need RealtimeAgent or RealtimeSession from @openai/agents-realtime
  * Frontend – uses native browser WebRTC instead of the OpenAI Agents SDK. It supports:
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

  | Feature	  | 01_embedded_agent_speech_aoai_native_WebRTC.html	| Proposed Azure version(01_embedded_agent_speech_openai(aoai).html) 
  | - | - | - 
  | Agent	| No Agent object | RealtimeAgent	 - manages the assistant.
  | Session	| RTCPeerConnection | RealtimeSession	-  manages the voice conversation.
  | MCP connection	| Azure native MCP configuration | MCPServerStreamableHttp	- connects the agent to your MCP server.
  | Tool execution	| Azure Realtime service | Agents SDK	
  | Audio transport	| Native WebRTC| Managed by Agents SDK 
  | Token | Backend-generated Azure token | Pasted ephemeral key	

* Can we use RealtimeAgent with Azure OpenAI? (01_embedded_agent_speech_aoai.html)
  * Yes. The Agents SDK supports Azure OpenAI Realtime connections.
    1. server.js generates an Azure ephemeral client token.
    2. 01_embedded_agent_speech_aoai.html creates a RealtimeAgent.
    3. The agent connects to the Azure Realtime deployment using RealtimeSession.
    4. The session connects to your MCP server.
    5. The Agent SDK manages the agent's tools and conversation.

* There is one important distinction: we need to decide whether MCP is managed by the Agents SDK (MCPServerStreamableHttp) or configured as a native Azure Realtime MCP tool.
  * These are two different integration approaches.

* My recommendation
  * Keep your original Agent-based design. It makes sense if you want to continue using the Agents SDK and its agent/tool abstractions.
  * I would update server.js to generate the Azure token and connection details, and update 01_embedded_agent_speech_aoai.html to use RealtimeAgent and RealtimeSession with Azure credentials.

*  In short: I removed the Agent because I chose the simpler native WebRTC approach, not because Azure requires us to remove it.

<img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/95ac8dc6-e2b1-41fa-9781-78943de5bafb" />

Important notes
1. MCP authentication: This example sends the optional MCP bearer token from the browser. That is suitable only for a short-lived, appropriately scoped token. For production, prefer a backend MCP proxy or a secure token flow.
2. MCP CORS: Your MCP server must permit requests from the browser application's origin. If it doesn't, browser-side MCP connections will fail.
3. MCP approvals: This example does not enable per-tool approval prompts. Add an approval policy before exposing tools that can modify data or perform consequential actions.
4. SDK imports: The HTML (01_embedded_agent_speech_openai.html) uses ESM CDN imports for convenience. For a production deployment, I recommend bundling @openai/agents with Vite and pinning a tested SDK version.


### Native WebRTC vs OpenAI Agents SDK

* For your Azure OpenAI voice assistant with MCP tools, I would recommend the OpenAI Agents SDK for the application layer, with Azure OpenAI Realtime as the voice model.

* However, there is an important distinction: native WebRTC and the Agents SDK are not necessarily competing technologies.
  * The Agents SDK can use WebRTC underneath.
  * The real choice is between managing the Realtime connection and tool orchestration yourself, or letting the SDK manage more of that work.

1. Native WebRTC vs OpenAI Agents SDK

| Area	| Native WebRTC	| Agents SDK
| - | - | -
| Audio connection	| You manage it	| SDK manages it
| Microphone handling	| You implement	| SDK handles much of it
| Conversation state	| You manage events	| SDK provides session abstractions
| MCP integration	| Native Azure MCP or custom tool handling	| Built-in MCP server abstractions
| Tool orchestration	| More manual	| Agent-based
| Tool approvals	| You implement	| SDK supports approval workflows
| Customization	| Maximum control	| Higher-level abstractions
| Complexity	| More code to maintain	| Less application code
| Debugging	| Direct protocol events	| SDK abstractions plus events
| Dependency	| Browser WebRTC APIs	| Agents SDK and its dependencies

2. What I recommend for your project: ```Recommended  Agents SDK + WebRTC```
  * You get both benefits:
  - WebRTC provides low-latency voice communication.
  - Agents SDK manages conversation history, tools, agent instructions, and tool execution. 
  
  * You do not need to choose one or the other.
    
    <img width="400" height="350" alt="image" src="https://github.com/user-attachments/assets/99f0ad4c-6f67-4558-b3c0-20c4c02102ba" />

3. When would I choose native WebRTC instead?
Choose native WebRTC without the Agents SDK if:
- You want complete control over every Realtime API event.
- You want to implement your own tool execution and MCP handling.
- You want fewer SDK dependencies.
- You're building a custom audio or protocol integration.
Choose Agents SDK if:
- You expect multiple agents.
- You want to add more MCP servers and tools.
- You want conversation history and handoffs.
- You want easier maintenance as the application grows.

4. Microsoft also recommends WebRTC for most browser-based Realtime audio applications.

### ephemeral client token (server.mjs)
* Your /api/realtime-token endpoint is deliberately sending the short-lived token to the browser so the browser can establish the WebRTC connection directly:
- token: the temporary client credential.
- callsUrl: the Azure Realtime WebRTC endpoint.

* The browser will be able to see this token in ```DevTools → Network```.
  * That is normal for this architecture.
  * The important security rule is that you must send only the ephemeral token—not your permanent Azure OpenAI API key.

Security recommendations
1. Keep your permanent Azure API key in .env on the server only.
2. Return only the short-lived ek_... token to the browser.
3. Generate a fresh ephemeral token for each new session.
4. Protect /api/realtime-token with your application's authentication and rate limiting.
5. Never store the ephemeral token in local storage or session storage.

* For your Azure OpenAI Realtime API, the ephemeral token expires after 10 minutes (600 seconds) by default.
  * You can configure it between 10 seconds and 2 hours (7,200 seconds)
 
* Important distinction
  
  | Item	| What happens
  | - | -
  | Ephemeral token	| xpires after 10 minutes by default
  | WebRTC session	| Can continue even after the token expires, if already established
  | New connection	| Requires a valid, unexpired token


* How to check the exact expiration
  * Azure returns an expires_at timestamp along with the token. Return it from your server:
    ```
    res.set("Cache-Control", "no-store").json({
        token: data.value,
        expiresAt: data.expires_at,
        callsUrl: `${realtimeBase}/calls`
    });
    ```
  * In your browser:
    ```
    const expiresAt = new Date(
        tokenData.expiresAt * 1000
    );
    
    console.log("Token expires at:", expiresAt);
    ```

* Can you configure it to 1 hour?
  * Yes. Include this in the Azure client-secret request body:
    ```
    {
        expires_after: {
            anchor: "created_at",
            seconds: 3600
        },
        session: {
            type: "realtime",
            model: deployment
        }
    }
    ```

* My recommendation: Keep the default 10 minutes for your voice assistant.
  * The token only needs to remain valid long enough to establish the session; an already-established session can continue beyond its expiration.

###  Inspect the available RealtimeSession methods
  ```
  console.log(session);
  
  console.log(Object.getOwnPropertyNames(Object.getPrototypeOf(session)));
    [
    'constructor',
    'transport',
    'currentAgent',
    'usage',
    'context',
    'muted',
    'history',
    'availableMcpTools',
    'getInitialSessionConfig',
    'updateAgent',
    'connect',
    'updateHistory',
    'sendMessage',
    'addImage',
    'mute',
    'close',
    'sendAudio',
    'interrupt',
    'approve',
    'reject'
  ]

  console.log(Object.getOwnPropertyNames(Object.getPrototypeOf(mcpServer)));
    ['constructor', 'name', 'connect', 'close', 'listTools', 'callTool', 'invalidateToolsCache']
  ```

* What these methods do
  
  | Method	| Purpose
  | - | -
  | connect()	| Connect to Realtime
  | close()	| Close the Realtime session
  | interrupt()	| Interrupt current assistant response
  | mute(true)	| Mute microphone
  | mute(false)	| Unmute microphone

### MCP (server.mjs)
* Without 
  ```
  tools: [
      {
          type: "mcp",
          server_label: "codex",
          server_url: "https://gitmcp.io/openai/codex",
          require_approval: "never"
      }
  ]
  ```
  
* Authenticaiton
  ```
  {
      type: "mcp",
      server_label: "my_mcp",
      server_url: process.env.MCP_SERVER_URL,
  
      authorization: process.env.MCP_BEARER_TOKEN,
  
      require_approval: "never"
  }
  ```
* API key authentication - If your MCP server expects a custom API key header instead:
  ```
  tools: [
      {
          type: "mcp",
          server_label: "my_mcp",
          server_url: process.env.MCP_SERVER_URL,
  
          headers: {
              "X-API-Key": process.env.MCP_API_KEY
          },
  
          require_approval: "never"
      }
  ]
  ```
  
  * You can also use:
  ```
  headers: {
      "Authorization": `Bearer ${process.env.MCP_BEARER_TOKEN}`,
      "X-Tenant-ID": process.env.MCP_TENANT_ID
  }
  ```
* ```require_approval: "never"``` means the Realtime API can call your MCP server's tools without asking the user for approval first.
  * """always"""	Requires approval before every MCP tool call.

  * When should you use each?
  - "never" — Trusted, read-only tools, such as searching documentation or retrieving information.
  - "always" — Tools that modify data, delete files, send emails, execute actions, or perform other sensitive operations.

* Important: "never" does not mean the MCP server requires no authentication. Authentication is configured separately using authorization or headers.
  * For your current Codex documentation MCP connection, "never" is reasonable because you're using it for information retrieval.
  
  <img width="400" height="250" alt="image" src="https://github.com/user-attachments/assets/d3a16c0a-a6b9-4366-af6d-7a3215578bac" />


  
