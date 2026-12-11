## The rise of AI agents

<img width="400" height="350" alt="image" src="https://github.com/user-attachments/assets/e8b3ef16-4c2e-4e45-ad34-58cd9a892900" />

<img width="350" height="250" alt="image" src="https://github.com/user-attachments/assets/45c9ff88-fa5f-411c-b6c4-6cc01edd2a90" />

* Figure 1.2 shows a side-by-side comparison of the assistant and agent patterns.
  * The key difference is where the human sits in the loop: the assistant requires per-step approval, while the agent operates against a higher-level goal.

  <img width="450" height="200" alt="image" src="https://github.com/user-attachments/assets/a76b07db-866c-425a-af69-ae7ade75c213" />

  <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/aee40907-1787-45ff-8e1a-e3601d3a32a3" />

* 4 patterns for LLM use are
  * 1) direct user interaction with LLMs
  * 2) assistant proxy (reformulating requests)
  * 3) assistant (tool use with approval)
  * 4) autonomous agent (independent planning and execution).

### Thinking like agents: ```sense-plan-act-learn (SPAL)``` cycle 
* Term agency to describe an agent’s ability to make decisions and use tools to complete a goal.
  * Internally, this means agents (LLMs) must be able to “reason” through the tasks needed to accomplish that goal.

  | Goals | Tasks | Tools
  | - | - | - |
  | Create an image | Create an image | create_image
  | Travel to Calgary (YYC) | Search for flights <br/> Book flights <br/>  Book hotels <br/> Book transportation | search_flights <br/> book_flights <br/> book_hotels <br/> book_transportation
  | Buy a computer | Search for computers <br/> Compare features and prices <br/> Order a computer | web_search <br/> web_search <br/> order

* Goals may be as simple (creating image) or complex (booking travel or buying)
  * The tasks needed to complete a goal are broken down to the tool level, so each task involves executing a tool.
  * Tools may be designed for specific tasks, such as creating images, or for more general uses, such as web search, which can support multiple tasks.
  * Tool output may then become the input to the next tool call, a process called ```tool chaining```.

  <img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/4373e84a-0863-45fe-b1e6-6cb1568c0566" />

* For earlier foundational LLMs (such as GPT-4), we had to use ```prompt-engineering techniques``` to get the model to reason step by step, create a plan, and execute  the tasks in that plan.
  * Today, most frontier models used to build agents include some capacity for ```reasoning and planning```, often surfaced explicitly through a ```thinking or reasoning``` mode.

### Agents act with tools
* An LLM or agent must be instructed on how to use tools, including how to define a tool’s inputs and handle its outputs.
  * Tools themselves are extensions of functions, and we often refer to them as ```tool functions```.
  * Figure 1.4 illustrates how an agent can be configured to use and then invoke a tool function.
    
  <img width="500" height="300" alt="image" src="https://github.com/user-attachments/assets/96181168-2295-4d4d-9b7e-f6cf6b9618ae" />

* Tools often wrap around API calls, databases, external applications, or other resources.
  * They allow the agent to act outside its own code and interact with external systems.
  * Various agent frameworks register a tool by annotating the underlying function: Python decorator, TypeScript decorator, configuration entry.
  * Tools can also fail, and how an agent handles those failures: APIs time out, databases return unexpected schemas, rate limits are hit, services go down, and arguments arrive malformed.
  * A well-built agent treats tool failures as part of normal control flow rather than as crashes.
  * It surfaces the error back to the model, lets the agent decide whether to retry, fall back, ask the user, or abandon the task, and limits the number of retries to avoid runaway loops.
 
### Introducing the Model Context Protocol
* MCP, developed at Anthropic, is an open standard based on JSON-RPC 2.0.
  * It is designed to let AI systems connect to external services consistently, securely, and efficiently.
  * JSON-RPC 2.0 is a lightweight remote procedure call protocol that defines a standard message format for requests and responses.
  * As a result, MCP tool calls follow a predictable, language-agnostic structure whether the server is written in Python, TypeScript, Go, or another language.

* Figure 1.5 illustrates how agent–MCP interaction works in practice, shifting tool development from a per-agent burden to a shared, reusable layer.

  <img width="450" height="250" alt="image" src="https://github.com/user-attachments/assets/8cb63ebd-3a64-47c2-9fe9-bd2a30933dd5" />

* Connecting agents to MCP servers typically involves setting up and running the server, then registering it with the agent.
  * From there, when the agent is assigned a task, it first ```calls list_tools``` on the server to get a list of available tools and descriptions.
  * Internally, the agent then decides which tool to use, executes it, learns from the result, revises as needed, and collects the final results.

* MCP addresses inconsistent tool access, unreliable data responses, fragmented integrations, code-extensibility limitations, and implementation complexity.
 * It also provides easy-to-build standardized servers.

### Understanding the 5 functional layers of an agent
* AI agent development can be expressed in terms of 5e functional layers: 1) persona (system prompt) 2) tools and actions, 3) reasoning and planning, 4) knowledge and memory and 5) evaluation and feedback.

  <img width="450" height="250" alt="image" src="https://github.com/user-attachments/assets/c03ff0e8-4d0a-466b-8b3a-8437aad29fa6" />

* The persona layer - represents the core role, personality, and instructions an agent uses to complete goals and tasks.

  <img width="450" height="250" alt="image" src="https://github.com/user-attachments/assets/03eb15d1-fbd1-4a76-b002-585b71a4b77c" />

* 2) The tools and actions layer - gives the agent the functionality to interact with and manipulate the external world.
  <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/7efaf07c-741e-4f89-8ca3-3a4b93ff1cb9" />

* 3) The reasoning and planning layer - helps an agent reason through and plan for complex goals that may require trial-and-error iteration.

  <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/e799c05e-2338-49fb-82f6-bdeb930bb6ba" />

* 4) The knowledge and memory layer - represents external information sources that can augment the agent’s context with external knowledge or connect it to past experiences (memories) from previous interactions.

  <img width="450" height="350" alt="image" src="https://github.com/user-attachments/assets/cc7d40bd-e134-4bca-8b86-17b2dc1f06cf" />

* 5) The evaluation and feedback layer - represents external agent mechanisms that can help improve response accuracy, encourage goal and task learning, and increase confidence in the agent’s overall output.

  <img width="500" height="350" alt="image" src="https://github.com/user-attachments/assets/f3534dda-d47a-4080-817c-0459ea5076e4" />

### Advancing to multi-agent systems
* Multi-agent systems include patterns such as agent flow assembly lines (sequential specialized workers), agent orchestration hub-and-spoke systems (central coordinators with specialized workers), and agent collaboration teams (agents communicating and working together with defined roles).
  
* The agent flow pattern (sequential assembly line) is the most straightforward multi-agent implementation.
  * In this pattern, specialized agents work sequentially like an assembly line, which makes the pattern ideal for well-defined, multistep tasks with designated roles.

  <img width="500" height="300" alt="image" src="https://github.com/user-attachments/assets/d960f901-b011-4d3b-bd73-e8105945e650" />

* The agent orchestration pattern - uses a hub-and-spoke model in which a primary agent plans and coordinates with specialized worker agents, transforming single-agent tool use into multi-agent delegation.

  <img width="450" height="350" alt="image" src="https://github.com/user-attachments/assets/ba7b58e4-4501-45b7-b5b3-621454f950a9" />

* The agent collaboration pattern - represents agents working as a team.
  * Agents communicate with each other, provide feedback and criticism, and can solve complex problems through collective intelligence, though with higher computation costs and latency.
  <img width="450" height="350" alt="image" src="https://github.com/user-attachments/assets/367fecb8-7cdb-45ea-93db-1162e17e7e7e" />
