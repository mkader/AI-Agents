## Architecting multi-agent systems
* Multiple agents can also work on subtasks or portions of a task simultaneously before merging results.
  * Independent tasks are delegated to different agents to execute in parallel.
  * A downstream agent or step then combines or synthesizes their outputs.

* Multi-agent architectures are more potent than single-agent systems.
  * Multiple agents are often more costly, have increased latency, and are more unpredictable.
  * With due diligence and by following best practices, multiagent architectures become easier to develop and maintain.

* Figure 4.1 shows the flow, orchestration (hub-and-spoke), and collaboration architectures

  <img width="400" height="300" alt="image" src="https://github.com/user-attachments/assets/294d8763-8e2f-4cec-989a-44e86f68c0f7" />

* look at what decision-making, control, and communication mean to agent systems.
  * Decision-making
    * Imagine a research agent who has gathered ten sources on a topic and now needs to choose which three to summarize.
    * The agent that makes that choice is the decision-maker.
    * In multi-agent systems, decision-making is the authority to commit to the next action based on available context.
    * When designing an architecture, two questions follow.
      * Which agent holds that authority? And
      * what context does it have access to when exercising it?
    * The right context matters as much as the right authority.
    * Too little context, and the agent decides blindly.
    * Too much context, and the relevant signal gets lost in the noise.
    * Architectures vary in how they constrain both.
  * Control
    * Imagine the same research agent has decided to summarize three sources.
    * The agent that fetches the sources, runs the summarization, and writes the result is the one with control.
    * Control is the authority to execute, distinct from the authority to decide.
    * An agent can have one without the other.
    * A planner agent might decide what to do without calling a tool, while a worker agent might execute tools without ever choosing what to execute next.
    * In agentic systems, control flows from agent to agent in sequential or parallel patterns, and the shape of that flow is one of the commitments an architecture makes.
  * Communication
    * Imagine a team of four agents working on a research report.
    * Should they all see each other’s intermediate notes, or should each one only see what the orchestrator hands them?
    * Communication is the question of what context flows between agents and how.
    * In collaborative patterns, agents share a common context so any of them can build on what the others have produced.
    * In hierarchical patterns, communication is mediated and selective, with the orchestrator deciding what each subordinate sees.
    * Open communication enables coordination at the cost of context bloat.
    * Closed communication keeps each agent focused on the cost of redundant work.
    * Neither is universally right; the architecture’s choice on this question shapes how the system feels in practice.
 
* In the flow pattern, decision-making, control, and communication are executed in an assembly line, flowing from agent to agent.
  * In the orchestrator pattern, decisionmaking is centralized, and communication flows from the central agent, while control is passed from the hub to the worker as needed.
  * Finally, the collaboration pattern allows decision-making and control to pass from agent to agent and all agents to communicate through a centralized channel.
  * Table 4.1 summarizes these details.

    <img width="350" height="200" alt="image" src="https://github.com/user-attachments/assets/653aacaa-5281-4cd7-8cde-eeac69cf435b" />

### Decision-making and control patterns

  <img width="641" height="837" alt="image" src="https://github.com/user-attachments/assets/3d1f74ee-f68d-4492-beeb-c205c0951d63" />

  <img width="450" height="250" alt="image" src="https://github.com/user-attachments/assets/a324142c-6dbd-4f08-8944-04759007d4a7" />

### Communicating with shared memory, message passing, and MCP
* Consider a concrete example.
  * The user asks a research orchestrator for a competitive analysis of three companies.
  * The orchestrator decomposes the work into 3 parallel research subagents, one per company, then a synthesis subagent that combines the results.
  * The right communication shape is for each research subagent to receive only the company name, the rubric, and the output schema.
  * Sending each one the full user request, the orchestrator’s plan, and the other companies’ partial findings would inflate cost on every call.
  * It would also force the research subagent to re-justify why it is researching its assigned company instead of one of the others.
  * The synthesis subagent has different needs.
    * It receives the three completed research outputs but not the orchestrator’s internal planning notes.
    * Each communication boundary is a deliberate decision about what context earns its place at that step. 

  <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/fa1b708a-f765-4978-869a-ca62af96e84d" />

  <img width="400" height="250" alt="image" src="https://github.com/user-attachments/assets/700674e3-f1c2-4e3f-8231-3216d15eeca9" />

### Channeling multi-agent coordination strategies
* Command, control, and communication are the first 3 Cs of building agents.
  * But there is a 4th C, coordination, that defines how agents can coordinate execution along a single path or across parallel or multiple paths of execution.
  * Figure 4.4 shows four examples of how agents may coordinate execution within flow and orchestration patterns.

*  Figure 4.4 shows four examples of how agents may coordinate execution within flow and orchestration patterns.
  * The figure shows the four most common strategies for assembling agents to execute tasks and coordinate output.
  * At the top, the sequential flow, or agent-to-agent pipeline, executes agents one after another.
  * Next is a parallel flow where the two middle agents execute simultaneously
 
  <img width="627" height="810" alt="image" src="https://github.com/user-attachments/assets/6452f678-c098-4d12-a09a-b978a5526d67" />

#### Sequential pipeline, agent to agen
* The sequential pipeline is the simplest agent-to-agent pattern
* Each agent runs one stage and passes its output to the next as input.
* The pattern is linear, deterministic, and the easiest of all the patterns to reason about.
* Issues
    * The first is data shape between stages. Each agent’s output schema becomes the next agent’s input schema, so changes anywhere in the pipeline ripple to every downstream stage.
    * The second is failure handling. A failure at stage three of a four-stage pipeline kills the whole run unless the pipeline is designed to retry, skip, or fall back.
    * The third is when to choose this pattern over the others. Sequential pipelines are the right shape when each stage genuinely depends on the previous one.
* This approach is well-suited for tasks naturally broken into ordered stages or a fixed workflow.
* It is commonly used in data processing or document workflows (e.g., cleaning > analysis > summarization) where each step’s output feeds the next.
* Costs
    * The first cost is latency. Each stage waits for the previous stage to complete, so the total time is the sum of stage times, even when some stages could have run in parallel.
    * The second cost is fragility. A failure at any stage stalls the entire pipeline unless each stage is wrapped in retries and clear error handling. 
    * The third cost is the lack of revision. Sequential flow is one-way, so a stage that produces poor output cannot be rerun without restarting the pipeline or building explicit revision logic on top.

#### Parallel delegation
  * The parallel flow is useful for speeding up workflows by handling independent components at once.
  * Imagine, for instance, an AI system processing text, images, and audio in parallel streams and then combining insights.
  * This pattern is also useful for exploring many possibilities concurrently, such as generating multiple solution drafts at once.
  * Parallel flow is not suitable when subtasks have strong dependencies or must be done in strict sequence.
  * If tasks are small or inherently serial, parallelization adds unnecessary complexity without much gain.

#### Hierarchical coordination
* In hierarchical coordination, a top-level manager or orchestrator agent breaks a complex goal into subtasks, assigns them to specialized worker agents with specific instructions, supervises their execution, and integrates the results.
* The picture is a “boss” agent overseeing several “expert” agents, where the boss is doing real planning and control work, not just splitting and merging.
* This pattern uses parallel execution underneath, but spends most of its complexity on the management layer.
The distinction from parallel flow look similar in a diagram and behave differently in practice.
* Parallel flow decomposes a task into independent pieces, runs them concurrently, and merges the results, typically with a simple aggregation.
  * The orchestrator in parallel flow is doing splitting and merging, not planning.

#### Iterative debate and refinement
* The iterative debate pattern is the most consequential multi-agent pattern in production agent systems, and it is worth slowing down on.
* Two or more agents work toward a high-quality output through repeated rounds of proposal, critique, and revision.
* The agents converge on a well-vetted solution rather than committing to the first plausible answer.
* The pattern comes in two main variants, and the choice between them matters.
  * In the symmetric variant, each agent both proposes and critiques.
    * Two equal peers argue toward consensus, taking turns making and challenging claims, with no fixed division of labor.
  * In the asymmetric variant, the roles are split.
    * One agent (the proposer or worker) generates candidate solutions, and another agent (the critic or judge) evaluates them, returns specific objections, and gates whether the work continues to the next round.
    * The asymmetric variant is the same shape as the iterative critique pattern shown earlier, scaled up to multiple proposers, multiple critics, or both.

#### Voting/best-of-N (ensemble)
* Here, several agents (or the same agent run multiple times) generate solutions for the same problem, and then a voting or selection mechanism picks the best answer or a consensus result.
* This could be a simple majority vote, a weighted vote (giving more weight to certain agents), or selection by a “judge” agent.
* Voting is useful for improving reliability and accuracy by combining multiple opinions.
* It’s common in scenarios like diagnostic systems or evaluations, where multiple models and agents assess an input, and the system chooses the majority or most consistent answer.
* It reduces the impact of any single agent’s error or bias, since outliers can be outvoted.
* The pattern is less effective when all agents are identical, because they tend to make the same mistakes, and voting on identical answers buys nothing.
* It is also inefficient when generating many answers is costly or slow.
* If a task has a single correct output that one agent can easily obtain, running N instances and voting is overkill.
* A naive majority vote can also fail when the majority is confidently wrong, usually because of a shared bias or shared misinformation in the agents’ context.
* A run that combines a Claude agent, a GPT agent, and a Gemini agent produces more varied responses than 3 instances of the same model, because the underlying training data, alignment, and reasoning style differ across providers.
* This is the strategy production systems reach for when correctness matters and budget allows.

#### Role-playing collaboration
* In role-playing, agents are assigned complementary roles and interact in a cooperative dialog to accomplish a task.
* A classic example is the CAMEL framework’s AI User and AI Assistant roles: one agent poses instructions or problems, and the other provides solutions; the two work step-by-step through the task.
* By simulating an instructorassistant (or client-developer, teacher-student) dynamic, the agents can clarify requirements and iteratively improve the output through their interaction.
* Use this when a task benefits from an interactive exchange or multiperspective brainstorming.
* For instance, in code generation, one agent can act as the “client,” describing requirements and testing code, while another is the “developer” writing the code.
* It’s also useful for generating conversational data or Q&A pairs, with one agent asking questions and another answering.
* The role interplay helps when the problem needs iterative clarification or creative back-and-forth.
* Role playing is not helpful if the roles don’t add new information or value; for simple tasks, a back-and-forth dialog just adds latency.
* There’s also a risk of circular or unproductive conversations if roles are poorly defined.
* Additionally, two agents might amplify each other’s errors if they lack an external check (for example, a mistaken assumption by the “user” agent could mislead the “assistant”).

#### Conditional routing (branching)
* This system includes a router agent or logic that directs an input to one of several specialized agents or workflows based on the input’s nature.
* Essentially, the first step is a classifier that decides “who should handle this?” and then hands off to the appropriate expert agent(s).
* For example, a user query might be analyzed and routed to a math problem-solver agent versus a legal-reasoning agent.
* Conditional routing is ideal for heterogeneous task loads in which not every agent should attempt every query.
* It is commonly used in customer-support bots or assistant frameworks that must handle multiple domains; the router can send technical questions to a technical expert agent or billing questions to a finance agent.
* This ensures each task is handled by the most qualified agent or chain.
* This approach is not needed when all inputs are similar or one generalist agent can handle them.

#### Peer-to-peer network
* In this approach, there is no central coordinator; agents communicate and cooperate in a decentralized peer-to-peer manner.
* Each agent shares knowledge or partial results with others, and the team converges on a solution collectively.
* This emergent coordination can involve broadcasting information or negotiation among agents instead of a top-down plan.
* Peer-to-peer is especially useful for distributed decision-making and scenarios requiring high robustness.
* For example, in a cybersecurity monitoring system, multiple detector agents might exchange alerts and insights to collectively identify threats without relying on a single leader.
* Decentralized setups can be more fault-tolerant (agents can pick up slack if one fails) and adapt dynamically as agents join or leave.
* Because no single agent oversees the process, this pattern is harder to design and debug.
* So it’s not advisable for tasks that need strict global control or a clear sequence of actions, because a free-form network might suffer from race conditions or inconsistent views.
* Communication overhead can grow quickly as each agent interacts with many peers.
* If agents do not have a shared strategy or conflict-resolution method, the system can drift or deadlock.
* Like other complex plans, it is inefficient for small teams or straightforward problems where a simple plan would suffice.
  
* Table 4.4 summarizes when to use, and when not to use, this more detailed list of agent architectural patterns.
  <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/5067c41e-53b0-45bc-a816-2af783fd7bc1" />

## Balancing agents with agentic flows
### Transforming agents to agent flows
* Build your first system using a single agent.
* Add functionality (more tool use and complex instruction prompts) to an agent.
* When agents become overloaded, need to break one agent into multiple agents.
* There may be various reasons for transforming a single agent into a flow of agents, including
  * Overload - too many tools, prompts),
  * Specialization -  Agents work better when highly focused on a specific task or goal),
  * Cost/latency — tools and communication (context) represent additional tokens that may provide limited or no value in each LLM exchange.
    
* Figure 4.5 demonstrates how a single monolithic agent can be decomposed into a flow of role-based agents.

  <img width="300" height="450" alt="image" src="https://github.com/user-attachments/assets/281c576e-6c48-4c6c-8bcf-fc7f4cdbbf29" />

* Listing 4.1 Single Agent with Multiple MCP (above figure 4.5).
  * the agent consumes tools from multiple MCP servers and requires knowledge of how to use each one.
  * the servers are created and wrapped in the same context.
  * This allows all 3 servers to be cleaned up after the agent completes its goal.

  <img width="300" height="450" alt="image" src="https://github.com/user-attachments/assets/97e63db5-7753-4338-b97d-83ddaa8ec94c" />

* Run the code and the agent will respond with the filename where the research plan was saved.
  * A single agent loaded with 30 tools and 4,000 tokens of system prompt typically shows measurable drops in selection accuracy compared to the same agent with 8 tools and 1,500 tokens.
  * Each tool’s JSON schema and description gets sent on every LLM call, so a tool count of 30 might add 6,000 to 12,000 tokens of overhead per call before the user’s prompt is even processed.
  * At Claude Sonnet 4.6 input rates, that is roughly $0.02 to $0.04 per call in pure tool-description overhead, multiplied across every step of an agent loop.

  <img width="650" height="350" alt="image" src="https://github.com/user-attachments/assets/cd8997c8-7374-4312-8002-982233558d02" />

 * 01_single_agent_multiple_mcp.py [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/01_single_agent_multiple_mcp.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/01_single_agent_multiple_mcp_sd.md)  
 
### Building an agent-to-agent flow
* Agent-to-agent flows are similar to prompt chaining, where the output of one prompt is chained to the next.
  * The difference between prompts and agents is that agents can make decisions through tool use.
  * convert the single agent (figure 4.4 )to the multi-agent flow pattern shown at the bottom of the figure

* In general, when decomposing an agent, consider the roles it performs, then split the agent by role.
  * Breaking down by role allows you to better define the agent’s limitations and ownership, which also reinforces the role in the agent instructions and limits ownership to the tools required for that role.

* Listing 4.2, create a new agent for each MCP server and define a role specific to that server.
  * How you break up a single agent may vary based on the tools it uses, the roles you want, and your expected outputs.
  * As a rule, think about specializing agents first, and then map roles appropriate to those specializations.
 
 <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/cad175df-5c4f-4c6c-8e79-93722edab547" />

 * 02_agent_to_agent_workflow.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/02_agent_to_agent_workflow.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/02_agent_to_agent_workflow_sd.md)

### Agency and decision-making in agent flows
* Figure 4.6 shows an example of an agent flow with an external decision point implemented in code.
  * By coding this decision, we ensure that the output from the research agent is always above zero, effectively creating a guardrail to prevent unpredictable behavior.
  * Leaving this decision to the agent may result in this hard rule (guardrail) being bypassed.
 
  <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/3b6f1289-1dbe-4383-9e04-701ce2d36b8e" />
  
* Listing 4.3 shows the changes added to support this deterministic decision-making process (guardrail) in the agent flow.
  * As part of this update, we also updated the Research Tools MCP server to produce a random set of search sources.
  * This change simulates the variability of other tool use or processes.

  * We simulate a random number of search sources to reflect an LLM-powered agent’s stochastic process and output. 
   * Remember, we always must assume that output may vary unless we take steps to make it more deterministic through output typing or other patterns. 

  <img width="350" height="150" alt="image" src="https://github.com/user-attachments/assets/5c289ae5-44d0-43b7-ad91-5236cc5204d7" />

* Listing 4.4 shows the changes to the agents and agent flow needed to support this decision-making process. Code upated
  * The research agent - the structured output (ResearchSourcesModel) enforces the response shape at the SDK level, so the agent cannot return malformed data even if the underlying LLM tries to.
    * This makes it easy to confirm whether no sources are returned (the list is empty) or sources exist (the list contains strings).
    * If we allowed an unconstrained string output instead, we would need add parsing logic to extract sources.
  * Define the decision point as the check that determines how many search sources are returned.
    * If sources are returned, we create a dictionary to hold the inputs with labels.
    * When it is converted to a string and sent to the agent, it becomes a JSON input with the same labels, which helps the agent.
    * Instead of passing the input as a dictionary, we could pass the conversation history for each step.
    * But exchanging conversation history can confuse the agents, and it is generally better to give an agent only the information it needs.
    * This method also significantly reduces token overhead, but it still has limitations, which we will address in this chapter.
  * After the decision point, we continue by passing the research plan (either real or static) to the filesystem agent, which is then responsible for writing the file output.

  * Again, it is always best practice to output a consistent format and data type regardless of internal processes for agents and agent flows.

    <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/2179aa09-4b60-4031-be05-a7c9dd40e1eb" />

* 03_agent_to_agent_decisions.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/03_agent_to_agent_decisions.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/03_agent_to_agent_decisions_sd.md)
  
## Understanding handoffs in agent flows
* As we saw in the last section’s code example, managing the data flow between agents and external code requires strict adherence to typing and formatting.
  * How you implement typing and formatting varies based on the communication flow you want for your agent’s channel.

* Figure 4.7 shows three common communication patterns we use in agents.
  * On the left side of the figure is the enhanced agent handoff with a guardrail pattern used by the OpenAI Agents SDK.
    * The benefit here is that all communication can be filtered and monitored on the main conversation thread, maintaining context and limiting token overhead.
    * The disadvantage of this pattern is that restoring the conversation thread requires some finesse if the handoff breaks.

  <img width="400" height="400" alt="image" src="https://github.com/user-attachments/assets/e890df4c-0ebd-449b-8033-38675288d15d" />

### Agent-to-agent flow with handoffs
* The handoff pattern transfers control from one agent to another internally without the need to code the transition as we did earlier.
  * Handoffs reduce orchestration code but make dependencies implicit in prompts and harder to inspect.
  * Still, the agents themselves must know which agent they hand off to.
  * This means we need to modify the agent instructions and how we connect agents, as seen in the following listing.

 <img width="300" height="450" alt="image" src="https://github.com/user-attachments/assets/0e5b77e1-476b-400b-9e36-5100c6c38c3e" />

 * You will notice that the code has become simpler, and the transitions from agent to agent are more seamless.
   * But this also means that agents now need to explicitly explain which agent (by name) to hand off to for the next step in their instructions.
   * That means an agent can no longer live in complete isolation from the flow.
   * It also means that understanding all the connections in a complex agentic system may be challenging.
   * Fortunately, we have a few ways to visualize agent flows.

* max_turns=25 sets a safety ceiling on how many times Runner.run(...) can call the LLM during a single execution before aborting
  * OpenAI Agents SDK, 1 turn = 1 invocation of the LLM (plus whatever tool executions or handoff that response triggers)
  * Why 25 instead of the default?
    * The SDK's default is 10 turns (DEFAULT_MAX_TURNS)
    * In your 3-agent handoff chain, a typical run can easily brush past 10 turns: research_agent (1-2), thinking_agent (3-8+), filesystem_agent (9-11+)
    * Setting max_turns=25 gives the multi-agent handoff chain enough headroom to finish.
  * What happens if it hits turn 25 without finishing?
    * If the 25th LLM call still requests a tool or handoff instead of producing a final answer, Runner.run immediately stops and raises agents.exceptions.MaxTurnsExceeded
    
 * 04_agent_to_agent_handoffs.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/04_agent_to_agent_handoffs.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/04_agent_to_agent_handoffs_sd.md)

### Visualizing agent flows
* There are a few built-in benefits to using the handoff pattern with OpenAI built-in traces.
  * One is visualizing the flow graph of the agents using the code in listing 4.6.
  * The visualization does not yet show the MCP servers each agent consumes, but the agent-toagent flow is rendered automatically.

* The graph visualization of the agent flow is a good way to document your agent process because it gives you an overview of the flow.
 
* You can also view the agent flow on the OpenAI > Dashboard > Traces page. Figure 4.8 shows the draw_graph view beside the agent flow on the Traces page.

 <img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/75229c90-8369-48aa-a89b-272ff72680a6" />
  
* 05_visualizing_agent_flows.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/05_visualizing_agent_flows.py)

  <img width="300" height="400" alt="image" src="https://github.com/user-attachments/assets/a82010aa-b069-4982-9c3e-9379f471dfed" />

### Monitoring the handoff
* Currently, the default handling of the agent handoff does not indicate what data is handed off to the next agent.
  * Understanding what data passes from agent to agent can be crucial when debugging complex agent behavior that is not performing as expected.
  * To expose this data, we need to use the handoff wrapper function to monitor what passes from one agent to the next and why the handoff was made.
  * The next listing shows how this function is used to monitor and potentially validate the data passed from one agent to another.

 <img width="450" height="300" alt="image" src="https://github.com/user-attachments/assets/3d8354fc-0895-48ec-9b6d-b7ae7295a42c" />

* 06_agent_to_agent_monitoring_handoffs_gemini.py - [Code Used Gemini Model](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/06_agent_to_agent_monitoring_handoffs_gemini.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/06_agent_to_agent_monitoring_handoffs_gemini_sd.md)

* Using the callback function, we can see the data as it passes from agent to agent.
  * Additionally, we could process the data further and execute other agent workflows at the handoff point.
  * This may also seem like a good way to validate data as it moves from agent to agent, but there is a better pattern for this: ```the guardrail```.
  * As a guide, use callbacks to observe and log, but use guardrails when you want to block or correct bad data.
 
 ## Validating agent flows with guardrails
 * To successfully create complex agent flows, we need to validate the data that enters and exits a flow as well as the agent-to-agent transfers within it.
   * ```Guardrails``` provide this validation, but they are not just content filters.
   * A ```guardrail``` is a semantic circuit breaker that halts execution before a risky action is committed, which is a meaningfully different design pattern from filtering output after the fact.

* LLM-based guardrails run an additional model call (or several) per agent step, which adds latency and tokens to every interaction the guardrail covers.
  * For high-volume agent systems, the guardrail layer can rival or exceed the cost of the agent itself.

* Cheaper alternatives exist and should be the first move where they apply.
  * Regex and schema validation catch malformed outputs deterministically, but if overused, can increase latency.
  * Classifier models (small, fine-tuned models for toxicity, PII, and prompt injection) catch structured risks at a fraction of the LLM-call cost.
  * Code-based validation (assertions, type checks, business-rule predicates) catches violations the agent should never produce in the first place.

* LLM-based guardrails earn their cost when the validation is genuinely semantic and cannot be expressed as a deterministic rule.
  * Examples include checking whether an agent’s plan satisfies a fuzzy quality bar, whether a response is appropriate for the user’s apparent emotional state, or whether a tool call’s intent matches the user’s actual request.
  * These are the cases where deterministic checks fail because the validation requires understanding rather than matching.

* A practical defense-in-depth posture combines the layers.
  * Deterministic checks run first and cheaply, classifier models catch structured risks, and LLM guardrails handle the semantic cases that the cheaper layers cannot.
  * Using LLMs to validate LLMs has its own failure modes (the validator can be wrong in the same direction as the agent), which is one more reason not to make the LLM guardrail the only line of defense.

### Implementing input and output guardrails
* The figure 4.9 shows how the guardrails now wrap the agent and can be used to validate or correct the input.
  * We could use code or agents to perform this validation.

 <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/7e98965e-7d0e-4c13-a473-bc3377a67680" />

* Listing 4.8 shows agent input and output guardrails implemented with the Guardrail pattern exposed in the Agents SDK
   
 <img width="350" height="150" alt="image" src="https://github.com/user-attachments/assets/474c1963-c1ab-4aa5-aeee-bc550ab1a7fb" />
 <img width="300" height="450" alt="image" src="https://github.com/user-attachments/assets/2cfcb3d6-3825-43f4-8a55-7b42b95bf425" />

* 07_input_output_guardrails_gemini.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/07_input_output_guardrails_gemini.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/07_input_output_guardrails_gemini_sd.md)

### Using agents as guardrails
* Using agents to validate and guardrail other agents introduces complexity in these flows.
  * But the benefit of using an agent to perform complex validation, annotation, and data handling just by writing a prompt cannot be overstated.
  * Listing 4.9 shows our previous single agent with guardrails, powered by a guardrail agent.
  * The listing shows only the updated code and demonstrates replacing the string matching and length checks with agents.
  * If we need to update any validation rules or tests against input and output, altering the agent prompt is a simple matter.
  * This can be very powerful but also prone to catastrophic failures.

 <img width="250" height="450" alt="image" src="https://github.com/user-attachments/assets/aaf1038b-29a7-48c5-9ed9-ba5f143ae60e" />

 * As implemented by the Agents SDK, guardrails allow us to control input and output to an agent or agent flow.
   * In the Agents SDK, the guardrails pattern was not intended for use with handoffs.
   * This is because handoffs are treated as tools within agents, but that doesn’t mean we can’t use guardrails in agent-to-agent communication.

 * 08_agent_guardrails.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/08_agent_guardrails.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/08_agent_guardrails_sd.md)

### Adding guardrails for pass-off agent flows
* Using conversational flows is easier to write and manage, but the pattern is limited when you want to control agent-to-agent communication with precision.
  * Handoffs are tricky because the receiving agent has no native protection against malformed input, leaked context, or hostile instructions arriving from upstream.

* Three failure modes show up most often:
  * shape failure (the sending agent passes data in a structure the receiver does not expect),
  * context leakage (the sender passes too much history or planning state and distorts the receiver’s work), and
  * instruction injection (content from a tool result or upstream agent contains text the receiver treats as authoritative instructions).
    * Instruction injection has the highest stakes of the three because it can hijack the receiving agent’s behavior entirely.
    
* Guardrails plug each gap at the boundary, and the right place to put them is on highstakes handoffs (writes, sends, irreversible actions) rather than every handoff.
  * Listing 4.10 demonstrates using guardrails to control what information is passed off to another agent.
  * The listing shows the updated pass-off agent flow, using a guardrail to ensure the plan is detailed enough before passing it to the filesystem agent. 
    * Here, the guardrail may be tripped during the flow, requiring recovery and an alternative output. 
    * While this appears similar to a decision point in the previous example, guardrails are meant to be handled as failure points.

   <img width="250" height="450" alt="image" src="https://github.com/user-attachments/assets/bc0ae3c5-e4e7-4ec5-88a6-5cfc561f41a8" />

* 09_agent_passoff_guardrails.py - [Code RateLimit Error](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/09_agent_passoff_guardrails.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/09_agent_passoff_guardrails_sd.py)

  <img width="450" height="50" alt="image" src="https://github.com/user-attachments/assets/383c95b4-be5b-4861-b98f-80a1375e679b" />

* is_sufficiently_detailed is generated by the guardrail model, not hard-coded to True.
  * But the fallback you saw means it returned True in that run, because the code passes that value directly to tripwire_triggered.
  * A long plan can be judged sufficient whether the prompt (instructions) says 10 or 1,000 characters.
  * The guardrail agent’s instruction says the plan should be at least 1,000 characters.
    * But it asks the AI model to check that; your Python code doesn’t count the characters, so the result isn’t guaranteed.
* is_sufficiently_detailed is True when the plan passes the check.
    * But that value is assigned directly to tripwire_triggered, where True means “the guardrail failed.”
    * So a sufficiently detailed plan triggers OutputGuardrailTripwireTriggered, and your except block replaces it with the fallback message at line 155.
    * A plan marked insufficient would incorrectly pass instead.
    * Invert the condition: ``` tripwire_triggered=not result.final_output.is_sufficiently_detailed, ```
      * The fallback is then passed to the filesystem agent, which likely explains why that’s the text you see printed. 

* In this example, if the research plan wasn’t detailed enough, we could just as easily loop back to the thinking agent and ask it to try again.
  * The next listing shows a retry mechanism implemented to ensure the thinking agent always creates a detailed research plan.

 <img width="400" height="400" alt="image" src="https://github.com/user-attachments/assets/29b22492-0c4d-45ae-b2fe-03025632ed52" />

* We swap the latest agent input depending on whether this is the first pass to the thinking agent or a retry.
* We also take advantage of Python to easily convert simple types to strings and feed them into the agent.
  * code ``` result = await Runner.run(thinking_agent, final_output) ``` throws error
  * The above sentence doesn’t mean the SDK converts every Python object into agent input.
  * In your installed SDK, Runner.run accepts a string, a list of supported message items, or a RunState—not a Pydantic model (run.py).
  * Here, output_info is a ResearchPlanModel, with fields such as research_plan and feedback.
    * Pass the text you want the next run to receive, such as review.research_plan, or build a string that includes both the plan and feedback.
    * That makes the conversion explicit and avoids the “unhandled item” error.
    ```
    review = output_tripped.guardrail_result.output.output_info
    final_output = (
        f"Revise the plan using this feedback:\n{review.feedback}\n\n"
        f"Current plan:\n{review.research_plan}"
    )
    ```
* Recovery and retry loops are great for iterating toward better output and solutions.
  * No infinite retry, so limit the number of iterations.
  * Retries use more tokens, increase latency, and may not always catch or correct bad output, so be careful where and when you use them.
  
  * 10_agent_guardrails_retry.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/10_agent_guardrails_retry.py)
   
* use the pass-off pattern for more complex agent behavior, control, and communication, espe cially when connecting to external agents.
  * Nothing stops us from mixing and matching patterns through design or evolution.
  * for example, extend an agent flow by converting one node.
  * Listing 4.12 demonstrates, The code listing shows that the Orchestration agent now delegates to the other agents as if they were tools.
    * This lets the orchestrator control the whole process and delegate tasks.
    * If you review the code now, you will also notice that the agents are more compartmentalized
      
 <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/ad7ae108-cd4d-406d-ac85-676af64d6a61" />

  * 11_agent_orchestration_tools.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/11_agent_orchestration_tools.py)  / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/04_code/11_agent_orchestration_tools_sd.md)

   ```
   1. Agents-as-Tools Pattern: 
       orchestration_agent keeps full control of the conversation and delegates specialized sub-tasks to research_agent and filesystem_agent via @function_tool wrappers
   2. Per-Call vs. Session-Wide MCP Lifecycles:
       thinking_srv is managed by async with thinking_srv: in main(), staying alive across the entire orchestration run.
       research_srv and fs_srv are entered/exited inside each @function_tool call, spawning and tearing down their stdio MCP subprocesses on every invocation of research_agent and filesystem_agent.
   
   6.Create the research helper
       @function_tool exposes research_agent as a callable tool that another agent can use.
       It creates a “Research Agent”
       async with research_srv manages the server’s lifecycle while the agent runs.
       Runner.run(...) sends the supplied instructions to that agent. 
       The helper returns result.final_output, expected to follow ResearchSourcesModel.
   
   7. Create the filesystem helper
       @function_tool similarly exposes filesystem_agent as a tool for the orchestrator.
       It creates a “Filesystem Agent,” gives it read/write responsibilities, and connects it to fs_srv.
       While the server is active, Runner.run(...) gives the agent the requested filesystem task.
       The helper returns the agent’s final output as a string.
   
   8. Create the orchestration agent
       The “Orchestration Agent” is told to plan research, look for existing work, use research sources, use sequential thinking, and write the output to a text file.
       Its Python-defined tools are research_agent and filesystem_agent.
       Its tools list gives it access to the two sub-agent tools (research_agent and filesystem_agent).
       In main(), the sequential-thinking MCP server is assigned separately to orchestration_agent.mcp_servers, making its MCP tools available to the orchestrator while it runs.
   
   async with thinking_srv:: Starts the sequential-thinking MCP server once and keeps it alive for the entire run.
   Attach MCP server: Assigns [thinking_srv] to orchestration_agent.mcp_servers so the orchestrator can call sequentialThinking directly without spawning a sub-agent.
   ```
   
* Figure 4.10 shows an example Traces page while running this agent system.
  * On the Traces page, see all the agents executed as tools or delegation by the orchestration agent.
  * This also includes any other tools, as well as MCP servers.
  * The orchestration pattern provides direct control over other agents.

  <img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/67a00b07-6a5e-4c4b-977b-d6ffcb0bd593" />

* best way to improve an agent flow is to improve the agent instructions, limit outputs to structured data types, and implement guardrails where appropriate.
  * Keep things simple, avoid overly complex architectures, and you will build robust agentic systems successfully.
