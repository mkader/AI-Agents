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
  * AOAI Agents SDK (RealtimeAgent and RealtimeSession) 01_embedded_agent_speech_aoai.html - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/08_code/01_embedded_agent_speech_aoai.html)
  * Native WebRTC 01_embedded_agent_speech_aoai_webnative.html - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/08_code/01_embedded_agent_speech_aoai_webnative.html)

* Another version of the application (01_embedded_agent_speech_mcp.html) is provided in the chapter source folder.
  * It demonstrates providing the agent with an MCP server.
  * You can use any remote MCP server, even one that requires authentication, because the interface provides an option to supply an access token.
* 02_embedded_agent_speech_mcp_aoai.html - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/08_code/02_embedded_agent_speech_mcp_aoai.html)

### Hosting agents through an API
* hosting an agent in a web service and providing access to it through an API.
  * Listing 8.2 shows snippets of the code that handle a POST request from the client.
  * This pattern could be extended to wrap any agent or tool in a POST endpoint and return a simple, clean payload.
  * The underlying agent is the image generation agent we built in chapter 7 that demonstrates the agent-critic pattern (07_image_generation_agent.py).
  * All that code remains the same, and the listing shows only the API code. The agent code that uses the image generation tool is not shown.

 <img width="400" height="300" alt="image" src="https://github.com/user-attachments/assets/0e47fc14-157d-4395-b4b9-171c74d6a52f" />

* POST method because the request runs long, and the text description could be longer than a GET request would support.
  * The generate endpoint returns an image as an array of bytes, which makes it easy to handle.
  * We could likewise return the image as a base64 string, but the client would have to decode it.

* To run this code ``` uvicorn chapter08.02_app:app --host 0.0.0.0 --port 8000 --reload ```
  * call it using the cURL commands like this
   ```
   curl.exe -s -X POST "http://localhost:8000/generate" `
    -H "Content-Type: application/json" `
    --data '{"input":"an agent generating an image"}' `
    --output "out.png"
  
  or the PowerShell commands like this:
   Invoke-WebRequest -Uri "http://localhost:8000/generate" `
    -Method Post `
    -Headers @{ "Content-Type" = "application/json"; "Accept" = "image/png" } `
    -Body '{"input":"an agent generating an image"}' `
    -OutFile "out.png"
   ```

* Be patient, as image generation can take some time, see out.png in the root folder.
  * We now have an agent web service that produces images.

* 03_app.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/08_code/03_app.py)
