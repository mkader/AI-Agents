### LLMS
* LLMs are probabilistic token-predictors. Understanding tokenization and probability drives effective cost, context, and quality control.
* Modern LLMs go through an alignment phase after base training using techniques like ```Reinforcement Learning with Human Feedback (RLHF)```.
  * RLHF does not improve reasoning.
  * It teaches the model to follow instructions and respond conversationally. Reasoning improvements come from separate techniques like chain-of-thought fine-tuning. 
  
  <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/c38ec8f1-11d8-48b8-bb8a-a3c471d7f229" />

### Tokens
* We use the term tokenization to discuss the process of breaking up text into bite-sized pieces that an LLM can consume.
  * These tokens—words and word parts—are then converted to numerical indices in the LLM’s vocabulary.
  * The index numbers are then fed into the LLM, which outputs predictions of token indices, sampled and output as the next predicted token.
* The figure shows that the JSON is tokenized into 13 tokens, while the equivalent text is tokenized into 6 tokens. This indicates that text length is not a good indicator of the number of tokens.
* Text length does not equal token length: measure tokens (e.g., with tiktoken or the Agents SDK telemetry) to keep budgets and context windows in check.

  <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/607dd07c-0999-48c5-97f6-c4af4268517a" />

#### Tuning temperature, top-p, and more
* Tokens are not the only thing that shapes a model’s output. We can pass several parameters to the model that change how it behaves, and most of them carry trade-offs.

  <img width="450" height="350" alt="image" src="https://github.com/user-attachments/assets/2c42464e-4c7a-4aa6-a6a5-bf94f8a72af6" />

* Table 2.1 LLM parameters and how they can be used to control output
  
  | Parameter | Typical range | What it really does | When to raise / lower
  | - | - | - | - |
  | Temperature 0–2 | (default ≈ 1) | Scales every token’s probability before sampling. Higher = flatter distribution ⇒ more randomness/creativity. Lower = sharper ⇒ more deterministic, repetitive output. | Raise for brainstorming, fiction. Lower for consistent answers, code.
  | top-p (nucleus) | 0–1 (default ≈ 1) | Keeps only the smallest set of tokens whose cumulative probability ≥ p; renormalizes, then samples. Controls variety without letting low-probability “tail” tokens in. | Lower(< 0.9) for tight, on-topic prose. Higher (~1) for free-form generation.
  | max_tokens | 1–8192 + (modeldependent) | A hard ceiling on how many tokens the model may generate in the response. (Prompt tokens + max ≤ context window.) | Set just above the expected length. It prevents rambling and keeps cost down.
  | presence_penalty | –2 … +2 | Adds a penalty once a token has appeared; encourages new topics | Use 0.6–1.0 to avoid repeating alreadymentioned concepts.
  | frequency_penalty | –2 … +2 | Penalizes tokens in proportion to their current count; discourages   phrase repetition | Use 0.2–0.8 to reduce echoing or loops in long answers.

* In most cases, the only parameters you will modify are temperature (based on the agent’s role) and max tokens.
  * Setting max tokens limits response length, avoids expensive interactions, and acts as a guardrail against unexpectedly long outputs.
  * The seed parameter is also worth knowing about. When you pass the same seed, prompt, and parameters, the model returns the same output, which is useful for debugging and evaluation runs.

### Controlling LLMs with prompt engineering (agent persona)
* Carefully crafted prompts follow the basic rules of clear persona, front-loaded instructions, structured delimiters, few-shot examples, and chain-of-thought, steering LLMs toward reliable, on-spec output.

#### Applying core prompt techniques

* Table 2.2 Essential prompt techniques
  
  | Technique | Description | Example prompt snippet | How it works with agents
  | - | - | - | - |
  |  Assign a clear role or persona | State a role that sets vocabulary, tone, and depth. | “You are a senior DevOps engineer. Diagnose the Docker error below …” | Switch persona strings to create researcher, critic, or planner agents without code changes.
  | Front-load Instructions and use delimiters | Put the directive first; fence user data with unique markers. | Task: Summarize in ≤100 words. Article: ` | Always apply this practice with agents.
  | Be specific and detailed. | Supply concrete length, audience, and objective. | “Write a 200-word LinkedIn post in a friendly tone with two actionable tips …” | Prevents agents from producing outputs that violate word limits or brand tone.
  | Define the exact output format. | Provide a skeleton JSON / CSV / Markdown structure. | { "title": "", "key_points": ["", "", ""], "cta": "" } | OpenAI Agents SDK supports typed outputs, so this won’t be required in our examples.
  | Use few-shot examples. | Embed labelled examples as mini unit-tests. | Input: “Free Bitcoin!!!” ⇒ Label: Spam Input: “Team lunch?” ⇒ Label: Not Spam | Agents can store examples in a vector DB and retrieve similar ones at runtime for adaptive prompting.
  | Chain-of-thought for complex reasoning | Ask the model to think step by step, then answer. | “Let’s work this out step by step… Return only the final value.” | Produces an auditable reasoning trace that a critic or verifier agent can inspect before execution.
  | Emphasize positive instructions. | Say what to do, not just what to avoid. | “Explain using high-school language.” (versus “Don’t use jargon.”) | Positive phrasing lowers ruleviolation rates, boosting autonomous reliability.
  | Eliminate ambiguity | Replace fuzzy words with numeric bounds. | “Provide 3–4 key points under 50 words total.” | Agent guardrails can auto-check length and count and trigger retries if out of spec.
  | Pick the right model and settings. | Match model tier and generation knobs to the task. | model=gpt-4o, temperature=0.7, max_tokens=300 | Balances cost, latency, and reasoning depth so agents meet specifications.
  | Iterate and refine. | Treat each response as feedback; tighten and repeat. | After each run, log prompt + output; adjust length spec or add an example; rerun until >95 % on spec. | Logs feed a format-fixer sub-agent or fine-tune, creating a selfimproving agent pipeline.

* Sample research agent prompt

  <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/955aeab6-e8b9-46ed-9b9c-7f2527e943d4" />

* Prompt caching
  * In high-traffic production systems, prompt structure also affects cost and latency through prompt caching.
  * Most providers cache the static portion of a prompt (system instructions, persona, tool definitions) and charge a fraction of the input rate on cache hits.
  * Putting stable content at the top of the prompt and dynamic content at the bottom maximizes cache reuse, which can cut input costs by 90% on hot paths.

#### Thinking like an LLM
* In figure 2.4, we show an example workflow we want to convert into a prompt so an LLM or agent can execute it as a person would.

  <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/68eea10b-7cd9-4017-bd90-4cc55d8de515" />

* Listing 2.2 shows what the same workflow would look like as prompt instructions for an agent.

  <img width="400" height="400" alt="image" src="https://github.com/user-attachments/assets/4362d13e-c6d7-43c0-9290-b65eac1eda81" />

#### Avoiding common prompt pitfalls
* Well-structured prompts avoid common pitfalls (over-complexity, contradictions, ambiguous delimiters, or variable output) and make agents safer and cheaper.

* Table 2.3 Common pitfalls encountered when over-engineering prompts

  | Problem | Description | Solution
  | - | - | - |
  | Too complicated | A long, multitopic prompt can overwhelm the LLM’s context window, raise token costs, and create conflicting instructions. | Break the prompt into smaller, role-specific prompts (or agent steps). Each step handles one clear objective before handing off to the next role.
  | Contradictory | The prompt contains instructions that clash (e.g., “be concise” and “explain in depth”). The model must guess which rule to follow. | Read the prompt end-to-end as if you were the model; remove or rephrase conflicts. Use bullet lists to make priorities explicit.
  | Too simple | A single micro-prompt triggers many round-trips and network calls, adding latency and cost. | Consolidate related micro-tasks into one richer prompt, or grant the agent limited decisionmaking (e.g., tool use, function calls) so it can handle branches internally.
  | Inconsistent delimiters | Mixing “”” … “””, <<< … >>>, and markdown fences in one prompt confuses both the model and downstream parsers. | Adopt one delimiter style per prompt (e.g., <<<BLOCK … BLOCK>>>), and document it in your prompting guidelines.
  | Overly explicit | Stuffing dozens of rules or constraints into a single prompt increases length and the risk that some rules are ignored. | Keep only the critical constraints. If you must enforce many rules, split them across chained prompts, or add a guardrail step that validates and corrects the output.
  | Variable output | You have set a temperature of 0, but your prompt responses are still all over when given the same input. | Setting the temperature to zero only reduces variability. If you need a prompt to be always consistent, make sure you are explicit in your instructions, use delimi

### Building an agent with OpenAI Agents
* The OpenAI Agents SDK turns a prompt into a runnable agent; you can pin specific models and parameter settings to match the agent’s task profile.
### Building a minimal agent
*  Listing 2.3 shows a starting example for a research planning agent and the first step in our Deep Research agent workflow.
  *  This agent researches the topic and outputs a concise five-step plan

  <img width="350" height="350" alt="image" src="https://github.com/user-attachments/assets/20f8ae9f-befb-437f-ba2d-c750680a8de8" />

  * [01_agent.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/02_code/azure_openai/01_agent.py)

#### Setting the agent model and other parameters
* Listing 2.5 shows an example of setting an agent’s model and model parameters.
  * Planning to be consistent for this agent, so we set the temperature to 0.
  * At temperature 0, the model picks the highest-probability token at each step instead of sampling, which produces the same plan structure across runs and makes the agent’s behavior easier to debug and evaluate.
  * We left the other parameters at the defaults and specified the exact model we wanted to use; otherwise, the SDK would default to whichever model the provider currently points at.

  <img width="400" height="350" alt="image" src="https://github.com/user-attachments/assets/38448833-3812-44df-a628-92dbeef57cf0" />

  * When we run this agent multiple times with the same input, we should see more consistent outputs
  
    <img width="492" height="342" alt="image" src="https://github.com/user-attachments/assets/97e11187-3a2d-4f16-9c82-d542dc20017c" />

  * [02_setting_agent_model_parameters.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/02_code/azure_openai/02_setting_agent_model_parameters.py)
  
#### Controlling inputs and typed outputs
* Typed input/output schemas (Pydantic) eliminate brittle string parsing and keep multi-agent workflows stable despite the LLM’s stochastic nature.
* Figure 2.5 shows a simple workflow for agents and compares a workflow without input/output types with an agent workflow that uses input/output types.
  * When an agent uses typed outputs, those outputs can feed into another agent without the risk of response variability breaking the workflow.
  * Remember, LLMs are probabilistic token predictors, and there is always a chance that outputs will vary.
  * By strongly typing outputs and inputs, we avoid breaking or confusing an agent workflow.

    <img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/4a14f478-0484-41a1-bb9d-c96756e9fb1a" />

* Listing 2.7 shows the changes we must apply to the planning agent to support typed output from our earlier example.
  * Here, we use the Pydantic typing library to define the base data model.
  * We now expect the agent to output a list of tasks.

  <img width="400" height="350" alt="image" src="https://github.com/user-attachments/assets/d7113d20-afa5-480f-94f5-52ac4c61fb17" />

  <img width="450" height="250" alt="image" src="https://github.com/user-attachments/assets/079e350c-9f91-45a0-b8a3-26bc50a24864" />

  [03_output_types.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/02_code/azure_openai/03_output_types.py)

#### Tracing agents
* Built-in tracing in the OpenAI API exposes every LLM interaction and tool invocation, providing valuable visibility for debugging and optimization.
* Tracing is enabled by default when using the OpenAI Agents SDK with the OpenAI API.
  * You can check what your agents have been doing by visiting the OpenAI API website.
  * Figure 2.6 shows a screenshot of the traces interface for the Research Planning agent we saw earlier.

  <img width="450" height="350" alt="image" src="https://github.com/user-attachments/assets/3ae864ba-c4b5-4013-8ab4-01a5505f029a" />

* The OpenAI Traces dashboard is convenient because it works out of the box, but it is one option among several.
  * Open-source tools like LangSmith, Langfuse, Arize Phoenix, and Weights and Biases Weave provide framework-agnostic tracing that works across OpenAI, Anthropic, local models, and custom agent stacks.
  * For production agents, especially in regulated environments or with multiprovider setups, an external tracing layer is usually the right choice.

* The figure shows the Traces page on the OpenAI API site.
  * You must use the OpenAI API for your agent models to see results on this page.
  * You can view traces for your agents by clicking a workflow and viewing the results there.

* You can set a trace in your code to see more specific tracing, including the name of your workflow.
  * The following shows a code snippet that updates the Research Planning agent to use traces and customize the tracing output.
 
  <img width="350" height="200" alt="image" src="https://github.com/user-attachments/assets/9885965c-3a13-4996-9501-84f9eafa2408" />

* Now when you go to the Traces page on the OpenAI API site, you can select the named agent workflow and view the results, as shown in figure 2.7.

  <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/b8297194-3a81-4da7-80ba-c149f6959b59" />

* As shown in the figure, you select a response and then scroll down in the properties panel on the right to see the agent response output. 
  * Because the agent is outputting a type internally, the response output is JSON, which is then converted to the ResearchPlanModel.

* Viewing the trace of an agent and agent workflow can be essential as our agents become more complex.
  * This complexity can take many forms, from collaborating with other agents to working with tools.

  [06_agent_with_tracing.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/02_code/azure_openai/06_agent_with_tracing.py)

### Enhancing agents through tool integration
* Agents work best when they have agency, that is, the ability to make and execute decisions.
  * If we apply this rule to our current agent, the research planner, we can see it isn’t an agent.
  * The only thing we have developed thus far is a prompt step.
  * Building an AI workflow with prompt steps is viable and is called prompt chaining.

#### Providing agents with tools
* Tools are the capabilities available to an agent.
  * Actions are what the agent does with them.
  * A tool may be a code function that the agent can call, an external service exposed via a protocol such as MCP (Model Context Protocol), or a handoff to another agent.
  * We may build tools internally or consume external ones.
   
* Figure 2.8 shows patterns an agent may use to consume tools. In this chapter, we focus on internal use within the same code base.

 <img width="500" height="450" alt="image" src="https://github.com/user-attachments/assets/2a9cefc6-a28c-453e-81c1-84f1d78e9e44" />

* Listing 2.11 shows how we would extend our simple research planning agent with a get_research_sources tool.
  
  <img width="300" height="450" alt="image" src="https://github.com/user-attachments/assets/0905cfa2-6403-4e82-8d5a-38b210383f2a" />

* While you could provide a single agent with dozens of tools, tool count affects how well the agent picks the right one.
* Modern frontier models handle more tools than earlier models did, and the practical ceiling depends on how distinct the tools are from each other, how clearly they are described, and how capable the model is.
* Several of these are worth knowing, as shown in the following list:
 1. Tools are overhead.
    * The JSON description of every tool you register with an agent gets sent on every LLM call, and as we saw with JSON tokenization in section 2.1.2, that structure is not free.
    * Each tool description adds input tokens, and those tokens are paid on every call regardless of whether the tool is used.
    * For agents who make many calls per task, the cost adds up.
 2. Tools add complexity.
    * Each tool you register with an agent adds instructions to the prompt describing how to use the tool.
    * More instructions and longer prompts increase variability and the potential for failures in the system.
 3. Tools can fail.
    * Each tool adds another potential point of failure and another surface area where the agent may need to recover.
    * Robust agentic workflows minimize points of failure and plan for the failures that do happen.
    * The common patterns are retries with backoff for transient failures (network timeouts, rate limits), structured error returns the agent can read and respond to (rather than  raw exceptions that crash the loop), fallback tools or alternate paths when a primary tool is unavailable, and timeouts so a hanging tool does not stall the agent indefinitely.
 4. Tools are decisions.
    * When an agent uses a tool, it makes a decision, which can be both powerful and problematic.
    * Allowing an agent to decide to search for something is okay, but giving it a tool that can delete files may not be wise.
    * Be cognizant of the decisions you empower your agents to make, and be comfortable with Registers the tool with the agent the results if they make the wrong one.
    * If you allow an agent to delete files, expect it to delete all the files it has access to.

 * Tools are potent additions to agents, but they provide many opportunities for misuse and points of failure.
   * Therefore, limiting an agent’s tool use to only what it needs is essential.
   * Fortunately, OpenAI provides, through tracing, a helpful way to identify problems with tool use.

 [07_agent_with_tool.py](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/02_code/azure_openai/07_agent_with_tool.py)

#### Tracing agentic tool use
* Agent tool use can become complex quickly, and the OpenAI Traces page can be invaluable for debugging issues, improving performance, and optimizing workflows.
* Listing 2.12 shows an updated code example with our Planning Agent now using multiple tools. The agent now has two functions, and one depends on calling the previous one.

 <img width="250" height="400" alt="image" src="https://github.com/user-attachments/assets/3839c447-42b8-4735-9cb6-2d5c542ea855" />
 <img width="250" height="300" alt="image" src="https://github.com/user-attachments/assets/543c8b7c-512a-4289-a2d7-5c2cd9c92309" />


* Now the agent is instructed to first get the list of research sources and then use the new get_resource_url tool to look up the URL for each source.
  * This means the agent must make multiple tool calls, some of which depend on the initial tool call.
  * While this example is contrived, it demonstrates a typical pattern in agent tool use called ```tool chaining```.

* Tool chaining occurs when an agent uses the output of one tool to drive the input of another.
  * In some cases, the prompt instructions define what that chain looks like.
  * More often, we let the agent decide which tools chain into which.

* Modern frontier models can also issue multiple tool calls in parallel within a single response turn, when the calls are independent of each other.
  * An agent researching a topic might call a search tool, a calendar tool, and a knowledge base lookup all at once, then reason over the combined results.
  * Parallel calls cut latency significantly compared to sequential chains, but they work only when the tools do not depend on each other’s output.
  * The agent (or the developer designing the prompt) decides which is which.

* The OpenAI Traces page provides an excellent way to view this complex tool chaining. Figure 2.9 sh

  <img width="500" height="400" alt="image" src="https://github.com/user-attachments/assets/c4738ffd-c11e-4529-978c-ef9d707d273c" />

* As shown in the figure, all agent calls to use tools or prompt the LLM are tracked.
  * This lets us trace the tool chains by looking at the order of events and checking the inputs and outputs of tool calls.
  * From the Traces page, we can also see at a high level when each tool or prompt call is made and how much time it takes.

* This excellent tracing is included when using the OpenAI API.
  * If you want to use a different API, you can still use the Traces page, but you need to register for the API and use a key.
  * This is an advanced scenario we won’t go into in this book.

* As we saw in this chapter, agents can be easy to set up and run quickly.
  * But they can also get complicated quickly.
  * To help manage this complexity, tools like the Traces page can be invaluable for understanding what our agents are doing and when.

* Granting agents tools, local functions now and MCP-hosted services later, provides true agency; limit the tool list to reduce token overhead and failure risk.

* Tool chaining lets an agent sequence multiple tool calls autonomously; trace data reveals the decision path and highlights performance bottlenecks.
  
* Combining prompt engineering, model tuning, typed schemas, tracing, and curated tool sets yields production-ready agents that can confidently plan, reason, and execute deep research tasks.
