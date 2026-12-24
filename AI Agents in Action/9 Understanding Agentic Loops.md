# 9 Understanding Agentic Loops

### This chapter covers

* Dissecting the three levels of agentic loops
* Looping with a deep research agent
* Multi-agent orchestration loops
* Building collaborative agentic loops

Back in chapter 1, we explored the core agentic loop pattern—what we called the SPAL (sense-plan-act-learn) process loop. In this chapter, we expand our perspective from loops inside an agent to looping patterns outside the agent. These patterns are used to build long-horizon, goal-driven agents, such as those involved in deep research or, more broadly, systems known as **agent collaboration** workflows.

Enhancing agents with agentic loop mechanisms introduces new levels of command and control in both single-agent and multi-agent systems. This chapter explores three levels of agentic loops. These levels extend from the inner loop (SPAL) we already know, to long-horizon goal execution, and on to meta-guided looping in multi-agent systems. Along the way, we will examine practical applications of each level and how to introduce these patterns into your agent workflows.

## 9.1 Dissecting the three agentic loop levels

The inner loop (SPAL) is the first and core level of an agent. This loop enables an agent to iterate, explore, reason, and execute tasks to accomplish a goal. However, two additional levels of agentic loops can further extend an agent's capabilities: Level 2 is the task loop, and Level 3 is the meta loop.

### 9.1.1 Level 1: The inner loop (sense-plan-act-learn)

The Level 1 agentic loop works by wrapping an agent's execution in a controlled loop. This loop repeats continuously until the agent's goal is achieved or a termination condition is met. Figure 9.1 illustrates the Level 1 core agentic loop architecture. As shown, the agent starts with a goal and senses its current internal state (including context accumulated from previous iterations). It then plans its next action, executes that action using a tool, evaluates the result, and updates its internal state. Next, the agent decides whether the goal is complete; if not, it returns to the start of the loop carrying all learned information to continue to the next iteration.

![](./images/CH09_F01_Lanham4.png)

> Figure 9.1 The core agentic loop. The agent loops through sense, plan, act, and evaluate steps until the goal is complete or a termination condition is triggered. Internal state accumulates across iterations, giving each cycle more context than the last.

What makes this loop **agentic** is not simply a **while loop** in code, but the fact that the agent itself makes decisions at every step. The agent decides how to accomplish the goal, which tool to call, whether a result is good enough, and when to stop. The developer defines the goal, provides the tools, and establishes boundaries, but it is the agent itself that drives the iterative process.

In the figure, several important terms are highlighted: **goal** is the task the agent will perform; **plan** is how the agent performs the task; **tools** are how the agent takes action; **state (internal state)** is how the agent maintains context (memory); and **sense/decide** is how the agent determines when it has completed the task. In a Level 1 loop, all of these elements reside inside the agent.

Every level of agentic loop is built on these core elements: **goal, plan (iteration strategy), state, and decision (termination condition)**. Getting these elements right determines whether an agent converges reliably on high-quality output, runs indefinitely, or gives up prematurely.

### 9.1.2 Level 2: The task loop

Level 2 of the agentic loop is centered on externalizing the core elements (**goal-plan-state-decision**) outside the agent. This expands the range of goals an agent can continuously track and execute, moving from simple goals to very complex ones. Figure 9.2 shows examples of short-horizon and long-horizon goals we might ask an agent to perform, as well as how the Level 1 agentic loop concept is extended to a Level 2 agentic loop.

![](./images/CH09_F02_Lanham4.png)

> Figure 9.2 Comparison of short-horizon and long-horizon goals. You can see how this process elevates a single-agent inner loop into a Level 2 task-based outer agentic loop.

We introduce an additional outer loop to provide space for long-term planning and persistent state storage. Internally, the agent still maintains a plan and internal state, but those contents are ephemeral within the agent's inner loop. To accomplish long-horizon goals, the agent system must persist the plan and state externally.

By externalizing the agent's plan and state, a single agent can work across multiple short-horizon goals to achieve long-horizon goals such as deep research. This isn't just because we want to avoid exceeding the LLM's context window limit. Another reason is that, by design, general-purpose LLMs are not well-suited to long-running iterative processes. In recent years, agent-optimized LLMs have gained popularity, yet they still face challenges with massive context windows.

The mechanisms driving Level 2 are typically programmatic, deterministic wrappers built around the agent. As we will see later in this chapter, the planning process may involve a long-running sequential thinking server; state may be stored in process memory or a database; the decision may be a check in code; and the tool is the agent itself.

### 9.1.3 Level 3: The meta loop

Level 3, the **meta-agentic loop**, is an agent or multiple agents controlling inner Level 1 or Level 2 processes. The key distinction between Level 2 and Level 3 is that Level 2 is typically code-driven, whereas the meta layer is controlled by one or more agents. Figure 9.3 illustrates the introduction of the Level 3 meta loop, controlled either by an agent orchestrator or through collaboration among multiple agents.

![](./images/CH09_F03_Lanham4.png)

> Figure 9.3 Comparison between a Level 3 agentic loop using an orchestration controller and a more free-form collaboration pattern

Because a Level 3 meta loop is controlled by agents, where the agents sit within it determines the loop subtype: **orchestration** or **collaboration**.

In an orchestration-controlled meta loop, an agent responsible for delegating tasks encapsulates the **decide**, **state**, and **plan** elements within its own inner loop, and uses delegation subagents responsible for executing tasks as **tools**.

When the agent or agents responsible for decision-making become part of the loop itself, the system becomes an agent collaboration pattern. In this mode, multiple agents may or may not share **state** and **plan** components, depending on the use case.

Since we have already covered the inner agentic loop in depth, the remainder of this chapter focuses on the more advanced forms of agentic loop implementation: Level 2 task loops and both forms of meta loops (Level 3).

## 9.2 Level 2: Looping with a deep research agent

A deep research agent is perhaps the most widely known implementation of a Level 2 agentic loop. Here, "deep" refers to the broader search process the agent executes to accomplish longer-horizon, more in-depth research goals.

Research agents are already widely adopted, with all foundation model providers (Google Gemini, Anthropic Claude, and OpenAI ChatGPT) offering some form of deep research agent.

The difference between a great agentic loop and a runaway cost generator comes down to three factors:

1. How state is managed across iterations;
2. How termination conditions are defined;
3. How the agent is connected to external tools.

Get these factors right, and you have a system that converges reliably and produces high-quality output. Get them wrong, and you get a system that burns tokens in a loop without making meaningful progress.

Figure 9.4 shows the component architecture implementation of a Level 2 agentic loop. This figure expands on Figure 9.1 to show how the individual code components that make up a deep research agent are actually implemented. The entire workflow represents the code outside the agent that controls state, plan, tools, and decisions in the agentic loop.

![](./images/CH09_F04_Lanham4.png)

> Figure 9.4 The external components/code controlling the deep research agent, and how code flows through each outer step of the agentic loop

At the top of the diagram, the deep research process begins by introducing a long-horizon goal that the agent must continuously track. It then passes sequentially through each code component box in the diagram, maintaining the state and plan information that sit outside the agent in the Level 2 loop by creating, updating, or inspecting state and plan objects.

### 9.2.1 Creating initial state and plan

The process starts by initializing the `ResearchState` and `ResearchPlan` objects, as shown in the listing below. These objects maintain external state and planning outside the agent's execution and are shared across every iteration of the agentic loop.

##### Listing 9.1 01_research_state_plan.py (Research state and plan)

```python
from pydantic import BaseModel, Field

class SubTopic(BaseModel):
   """A single sub-topic within the research plan."""
   name: str
   status: str = "pending"  # pending | in_progress | complete
   notes: str = ""

class ResearchPlan(BaseModel):
   """Strategic plan that guides the research process."""
   sub_topics: list[SubTopic] = Field(default_factory=list)
   strategy_notes: str = ""

   def to_context(self) -> str:    #1
       return str(dict(
           sub_topics=[
               dict(name=st.name, status=st.status, notes=st.notes)
               for st in self.sub_topics
           ],
           strategy_notes=self.strategy_notes,
       ))

   @property
   def progress_summary(self) -> str:    #2
       if not self.sub_topics:
           return "No plan yet"
       total = len(self.sub_topics)
       complete = sum(1 for st in self.sub_topics
                      if st.status == "complete")
       in_progress = sum(1 for st in self.sub_topics
                         if st.status == "in_progress")
       return (f"{complete}/{total} complete, "
               f"{in_progress} in progress")

class ResearchState(BaseModel):    #3
   goal: str = ""
   findings: list[str] = Field(default_factory=list)
   sources_consulted: list[str] = Field(default_factory=list)
   follow_up_questions: list[str] = Field(default_factory=list)
   plan: ResearchPlan = Field(default_factory=ResearchPlan)
   iteration_count: int = 0
   max_iterations: int = 10
   status: str = "in_progress"

   @property
   def should_continue(self) -> bool:    #4
       return (
           self.status == "in_progress"
           and self.iteration_count < self.max_iterations
           and len(self.follow_up_questions) > 0
       )

   def to_context(self) -> str:    #5
       return str(dict(
           goal=self.goal,
           findings=self.findings,
           sources=self.sources_consulted,
           pending_questions=self.follow_up_questions,
           plan=self.plan.to_context(),
           iteration=self.iteration_count,
           remaining=self.max_iterations - self.iteration_count,
       ))
```

**Annotations**:
- #1 Helper function that converts the plan into a string context for use by the LLM
- #2 Property on the plan that returns a contextual string summary of plan execution progress
- #3 State object that can be passed between different iterations of the agent
- #4 Property used to determine whether the agent should continue researching
- #5 Helper function that converts the state into a string context for use by the LLM

`ResearchState` is essentially shared memory that tracks the state of each agent iteration in the loop. On the first iteration, the state object is empty, but as the agent iterates, it rapidly accumulates information. Similarly, `ResearchPlan` holds the strategy the agent will adopt on each iteration. In this example, the plan updates continuously as the agent iterates based on its observations, improving its understanding of how best to execute the search/research task.

The most critical design decision in Listing 9.1 is the `to_context` method, which serializes the accumulated state/plan into a dictionary string that the agent can consume. By controlling what information the agent sees on each iteration, we can manage context window usage and keep the agent focused on the most relevant information.

As findings accumulate over multiple rounds, you may want to summarize earlier findings rather than passing raw information directly.

### 9.2.2 Adding tools

After building the state, we need to set up the tools and MCP servers that the research agent will use. Listing 9.2 shows a typical internal (STDIO) MCP server implementation for connecting to the Brave Search service.

Note: You can use any MCP search service you like. In this example, we use Brave Search, which also requires setting `BRAVE_API_KEY` in the project's `.env` file. If you need a refresher on project setup, refer to Appendix A.

##### Listing 9.2 02_mcp_search_setup.py (MCP/Tools)

```python
async def create_search_server() -> MCPServerStdio:    #1
   server = MCPServerStdio(
       name="Brave Search",
       params={
           "command": "npx",    #2
           "args": ["-y", "@anthropic/brave-search-mcp"],
           "env": {"BRAVE_API_KEY": os.environ["BRAVE_API_KEY"]},#3
       },    
   )
   await server.connect()
   return server
```

**Annotations**:
- #1 Before running, you must set `BRAVE_API_KEY=your-key` in the `.env` file, or use another MCP search server
- #2 Node must be installed to use this MCP server.
- #3 Make sure to configure the corresponding API key for whichever search service you use.

In this example, only a single search source is used, though an agent may have access to multiple tools and MCP server resources. These resources can connect to external APIs (such as Brave Search), as well as databases, files, and other resources.

These tools can be used for searching, analyzing, aggregating, classifying, and a wide variety of other use cases. The possibilities here are virtually endless.

### 9.2.3 Understanding iteration body output

Before moving on to the main decision module, we first need to introduce the output produced by each agent iteration. Iteration output records the work that occurred during each round of the loop. This is where the agent senses, plans, acts, and learns.

In code, the iteration body typically takes the form of a call to `Runner.run()`, passing in the current state/plan as context, and then parsing the agent's output to update the state.

The iteration output (`ResearchIteration`) should be designed so that the agent produces structured output that the loop controller can parse. This is important because the loop controller needs to extract specific information from each iteration:

- What the agent discovered;
- What the agent wants to do next;
- Whether the agent believes the goal has been achieved.

The listing below shows a strongly typed output model for a research iteration. This model also includes a sub-object for tracking sub-topic updates.

##### Listing 9.3 03_iteration_output.py (Iteration body)

```python
class SubTopicUpdate(BaseModel):    #1
   """An update to a single sub-topic in the plan."""
   name: str
   status: str  # pending | in_progress | complete
   notes: str = ""

class ResearchIteration(BaseModel):    #1
   """Output from a single research iteration."""
   summary_of_findings: str    #2
   sources_used: list[str]     #2
   follow_up_questions: list[str]     #2
   goal_satisfied: bool     #2
   confidence: float     #2
   reasoning: str     #2
   plan_updates: list[SubTopicUpdate] = []       #3
   new_sub_topics: list[SubTopicUpdate] = []    #4
   strategy_notes: str = ""
```

#1 Using nested objects is an excellent way to enforce structured formatting in agent outputs.  
#2 These fields require the agent to self-assess and output key metrics and statuses during the iteration, such as judging with high confidence whether the goal has been satisfied.  
#3 Updates to be applied to the plan for the next iteration.  
#4 A set of sub-goals (topics) identified by the agent that still need to be addressed.  

Using strongly typed output here is non-negotiable. Without it, you would be forced to parse free-text responses to determine loop control flow, which is brittle and error-prone.

The `follow_up_questions` and `goal_satisfied` fields are especially important because they drive the next iteration. When this list is empty, or the goal is marked as satisfied, it signals to the state object that nothing remains to investigate. That triggers termination.

##### Strongly typed output in agents

Note that when we use strongly typed outputs in the Agents SDK, we do not explicitly specify the output format in the agent's instructions. The SDK handles passing the output schema as part of the instructions.

By letting the SDK manage output types, we avoid having to update the agent's instructions every time we modify the class structure.

### 9.2.4 Termination gate

The termination gate is the decision point at the end of each iteration that determines whether the loop should continue or exit. As discussed earlier, termination conditions should always be layered. Here are the priorities you will likely want to consider:

* **Hard limit** — Maximum number of iterations. This is your safety net and should always be present. The limit is set based on how long you want the agent to run to produce high-quality output.

* **Budget limit** — Maximum token consumption or maximum cost expenditure. For cost-constrained production systems, this is critical. To better control costs, you can reduce the number of tokens the agent consumes per iteration.

* **Goal satisfaction** — The agent declares the goal complete. This is the ideal exit path, though it is also an internal self-assessment that may be biased. To address this bias, you can introduce another goal-checking agent to make the judgment.

* **Quality threshold** — An external evaluator or the agent's own assessment exceeds a minimum confidence threshold. Because this is a self-assessment process, you may want to use a quality-evaluation agent, or a combined goal/quality agent, to govern this process.

* **Stagnation detection** — The agent's output shows no meaningful change over **N** consecutive iterations. This prevents loops with diminishing returns. The `to_context` function can help standardize outputs and track major changes.

Hard limits and budget limits are defensive mechanisms and are non-negotiable. Goal satisfaction and quality thresholds indicate that the agent is performing the task well. Stagnation detection provides a safety net when the agent isn't failing, yet isn't making progress—preventing it from repeatedly rephrasing the same findings or running similar searches.

##### Stagnation is harder to detect than failure

A failing agent usually throws an error or returns an empty result, both of which are easy to catch. A stagnating agent returns plausible-looking output that is not meaningfully different from what it generated two rounds ago.

To detect this, compare the semantic overlap between summaries of consecutive iterations. You can convert both texts into vector embeddings and compute their cosine similarity to check semantic overlap.

If two consecutive iterations overlap beyond a certain threshold (such as 85%), terminate the loop and return the current results, since additional iterations are no longer adding value.

##### The cost of unconstrained loops

An agentic loop without hard termination conditions is a production incident waiting to happen.

Every iteration consumes tokens, incurs API costs, and adds latency. During development, it can be tempting to let the agent loop until it is "happy," but in production you must always set a maximum iteration count and a cost cap.

Even if you trust your agent's judgment about convergence, a defensive maximum limit still protects the system from a model getting stuck in a reasoning loop or endlessly searching for information that simply doesn't exist.

### 9.2.5 Writing the deep research loop

Now let's assemble the complete research loop. Listing 9.4 shows the complete deep research agent implementation.

This includes the loop controller, agent definition, MCP server setup, and termination code. Notice how state flows from one iteration to the next, and how the termination conditions work together.

This code covers the entire iterative loop shown in Figure 9.4, except for the final helper agent responsible for assembling everything into a formatted output report.

Notice that the agent instructions tell the agent that it is operating inside a loop environment. The instructions also show how the plan and state are initialized and how stopping conditions are set.

As indicated in the listing, you will also generally want to choose a model capable of executing tool calls effectively to complete each sub-topic or task.

##### Listing 9.4 04_deep_research_loop.py (Agent initialization)

```python
research_agent = Agent(
   name="Deep Research Agent",
   instructions="""    #1
You are a deep research agent.
Your goal is to thoroughly research a topic by searching for
information, reading results, and synthesizing findings.

RESEARCH PLAN:
- On your FIRST iteration (when no plan exists yet), analyze the
 research goal and create a plan by returning sub-topics in
 new_sub_topics. Each sub-topic should be a distinct aspect of
 the goal. Set status to "pending" for unstarted topics and
 "in_progress" for the one you are currently researching.
- On SUBSEQUENT iterations, update existing sub-topics via
 plan_updates (change status to "in_progress" or "complete",
 add notes summarizing what was learned). You may also add
 new sub-topics via new_sub_topics if you discover the research
 requires areas not in the original plan.
- Use strategy_notes to record high-level observations about
 your research approach or adjustments to strategy.

Each iteration, review your plan and accumulated state, identify
gaps, search for new information, and update your findings.
follow_up_questions should contain specific search queries for
the next iterations. The plan provides strategic direction while
follow_up_questions drive tactical execution.

When you believe you have sufficient information to answer
the research goal comprehensively, set goal_satisfied to true.
""",
   model="gpt-5.1",        #2
   output_type=ResearchIteration,
)

def apply_plan_updates(    #3
   plan: ResearchPlan, iteration: ResearchIteration
) -> None:
   """Apply plan changes from an iteration to the mutable plan."""
   existing = {st.name: st for st in plan.sub_topics}
   for update in iteration.plan_updates:
       if update.name in existing:
           existing[update.name].status = update.status
           if update.notes:
               existing[update.name].notes = update.notes

   for new_st in iteration.new_sub_topics:
       if new_st.name not in existing:
           plan.sub_topics.append(
               SubTopic(
                   name=new_st.name,
                   status=new_st.status,
                   notes=new_st.notes,
               )
           )

   if iteration.strategy_notes:
       plan.strategy_notes = iteration.strategy_notes
```

**Annotations**:
- #1 The agent instructions inform the agent that it is running in a loop environment.
- #2 A model capable of effectively executing the required tools to complete each sub-topic/task.
- #3 Updates the plan using the updates provided in the iteration body output.

There is a lot packed into Listing 9.4, so let's break down the key design decisions step by step.

First, the `to_context` method passes only the most recent five findings to the agent. This is a deliberate trade-off between context richness and context window management.

In a loop running 10 iterations, passing every finding would consume a significant portion of the context window. That would reduce the space available for the agent to think and process tool results.

By truncating to the latest findings, we keep the agent focused on the newest information while trusting that earlier findings have already been synthesized and absorbed into subsequent content.

Next, the loop pops questions from the front of the `follow_up_questions` list and appends new questions to the end. This creates a breadth-first exploration pattern.

If you want a depth-first exploration pattern (following the current research thread completely before moving on to the next direction), you should pop questions from the end of the list instead.

Choosing between breadth-first and depth-first exploration is a tunable parameter that should match your research scenario.

In effect, what is being executed here is a **tree-of-thought search**.

##### Listing 9.5 04_deep_research_loop.py (Full research loop)

```python
async def run_research_loop(    #1
   goal: str, max_iterations: int = 10
) -> ResearchState:
   search_server = MCPServerStdio(
       name="Brave Search",
       params={
           "command": "npx",
           "args": ["-y", "@anthropic/brave-search-mcp"],
           "env": {"BRAVE_API_KEY": os.environ["BRAVE_API_KEY"]},
       },
   )
   async with search_server:
       agent = research_agent.clone(
           mcp_servers=[search_server]
       )
       state = ResearchState(    #2
           goal=goal,
           max_iterations=max_iterations,
           follow_up_questions=[goal],
       )

       while state.should_continue:    #3
           state.iteration_count += 1
           question = state.follow_up_questions.pop(0)
           input_context = dict(
               current_question=question,
               accumulated_state=state.to_context(),
               research_plan=state.plan.to_context(),
           )
           print(f"\n--- Iteration {state.iteration_count} ---")
           print(f"Investigating: {question}")

           result = await Runner.run(
               agent, input=str(input_context)
           )
           iteration = result.final_output

           state.findings.append(iteration.summary_of_findings)
           state.sources_consulted.extend(iteration.sources_used)
           state.follow_up_questions.extend(
               iteration.follow_up_questions
           )
           apply_plan_updates(state.plan, iteration)

           if iteration.goal_satisfied:    #4
               state.status = "complete"
               print(f"Goal satisfied (confidence: "
                     f"{iteration.confidence:.0%})")

           print(f"Found: {iteration.summary_of_findings[:100]}...")
           print(f"New questions: {len(iteration.follow_up_questions)}")
           print(f"Plan: {state.plan.progress_summary}")

       return state

async def main():    #5
   state = await run_research_loop(
       goal="What are the latest advances in solid-state batteries "
            "and which companies are leading commercialization?",
       max_iterations=8,
   )
   print(f"\n{'='*50}")
   print(f"Research complete after {state.iteration_count} iterations")
   print(f"Sources consulted: {len(state.sources_consulted)}")
   print(f"Status: {state.status}")
   print(f"Plan progress: {state.plan.progress_summary}")
   if state.plan.sub_topics:
       for st in state.plan.sub_topics:
           print(f"  [{st.status}] {st.name}")
   for i, finding in enumerate(state.findings, 1):
       print(f"\nFinding {i}: {finding[:200]}...")

asyncio.run(main())
```

**Annotations**:
- #1 Main code executing the complete Level 2 agentic loop.
- #2 Initializes the primary state object.
- #3 Executes the loop until the agent satisfies a stopping condition or exceeds the maximum iteration count.
- #4 If the goal is satisfied, prepares to exit the loop.
- #5 Main loop that runs the research loop and outputs the results.

Notice that the MCP server is created and connected inside `run_research_loop` using an async context manager.

This ensures the server is properly shut down when the loop completes, even if an exception occurs along the way.

Never leave MCP servers running after a loop exits. They consume resources and can cause port conflicts on subsequent runs.

### 9.2.6 Synthesizing the final output

Once the loop finishes, we have a list of findings, yet we still don't have a coherent, well-structured research report.

Those findings are snapshots from individual iterations and may contain overlapping content, contradictions, or missing sections.

To produce a polished final output, we run a separate **synthesis agent** that uses the accumulated state to generate a unified report.

Listing 9.6 shows the synthesis agent and how it is invoked after the loop completes.

This agent is deliberately kept separate from the research agent to maintain a clear separation of concerns:

- The research agent is responsible for exploration;
- The synthesis agent is responsible for organizing and summarizing.

##### Listing 9.6 05_research_synthesis.py (Synthesis agent)

```python
class ResearchReport(BaseModel):    #1
   title: str
   executive_summary: str
   key_findings: list[str]
   sources: list[str]
   confidence_assessment: str
   gaps_and_limitations: str

synthesis_agent = Agent(    #2
   name="Research Synthesizer",
   instructions="""
You are a research synthesis agent.
Given a set of research findings, their sources, and the
research plan with sub-topics, produce a comprehensive,
well-structured research report.
Use the research plan's sub-topics as a structural guide
for organizing your report sections.
Identify themes, resolve contradictions between findings,
and note any gaps or limitations in the research.
Mark any plan sub-topics that were not fully completed
as gaps in your report.
""",
   model="gpt-5.1",    #3
   output_type=ResearchReport,
)

async def synthesize_research(state: ResearchState) 
-> ResearchReport:    #4
   synthesis_input = dict(
       goal=state.goal,
       all_findings=state.findings,
       all_sources=list(set(state.sources_consulted)),
       iterations_completed=state.iteration_count,
       final_status=state.status,
       research_plan=state.plan.to_context(),
   )
   result = await Runner.run(
       synthesis_agent, input=str(synthesis_input)
   )
   return result.final_output
```

**Annotations**:
- #1 Strongly typed report structure for the final output.
- #2 A separate synthesis agent with clear responsibilities.
- #3 Choose a model capable of organizing output, but avoid picking an overly intelligent model that might try to perform extra research work, which advanced reasoning models can tend to do.
- #4 Function that prepares the synthesis input, invokes the agent, and returns the structured report.

Notice that in the synthesis step, we pass **all findings** to the synthesis agent rather than just the last five. Because the synthesis agent runs only once—outside the loop—context window pressure is lower. The synthesis agent also receives the final status, indicating whether the research goal was fully achieved or the loop terminated early. That status allows the agent to appropriately caveat or contextualize the report.

##### Separation of concerns in agentic loops

It is tempting to have the research agent generate the final report on its last iteration, but resist that urge. The research agent's job is exploration and discovery. The synthesis agent's job is organization and structure. When you merge the two responsibilities, you end up with agents that start optimizing report structure mid-exploration, which degrades search quality. Keep them separate so each agent can focus on what it does best.

### 9.2.7 When to use an agentic loop

Not every agent needs a loop. Use an agentic loop when a task exhibits one or more of the following characteristics:

* **Iterative discovery** — The agent cannot obtain all required information in a single step. Research, analysis, and exploration tasks almost always fall into this category.

* **Progressive refinement** — The output improves with each iteration. Writing, summarization, and content generation tasks benefit from an iterative drafting process.

* **Batch processing** — There is a queue of tasks to work through, and the agent processes items one by one or in small batches.

* **Conditional branching** — The agent's next action depends on the outcome of the previous step. Diagnostic agents, troubleshooting workflows, and decision trees use this pattern.

* **Multisource aggregation** — The agent needs to combine information from multiple sources, and relevant sources are discovered during execution rather than known upfront.

Conversely, avoid agentic loops for tasks meant to be handled in a single pass. Classification, simple Q&A, and format conversion typically do not benefit meaningfully from iteration. Adding loops to these tasks only adds latency and cost without improving quality.

### 9.2.8 Building a repetitive task loop agent

The second major pattern of agentic loops is **repetitive task completion**. Unlike research agents focused on exploration and discovery, task agents have a well-defined queue of work and process items sequentially. Examples include:

- Batch-processing invoices;
- Transforming a series of documents;
- Running tests against multiple endpoints;
- Migrating records from one system to another.

Figure 9.5 illustrates the architecture of a repetitive task loop agent. The agent maintains a task queue, processes one item per iteration, updates a progress tracker, and continues until the queue is empty or a termination condition is met.

![](./images/CH09_F05_Lanham4.png)

> Figure 9.5 Workflow of a repetitive task loop agent. The agent pulls items from a task queue, processes each task using tools from an MCP server, records results, and tracks progress until the queue is empty or a stopping condition is triggered.

Again, the state (the queue of task items) and the decision flow reside outside the agent executing the work. Because the agent is iterating through a well-defined list, this variant of the agentic loop does not require an external plan.

The file `07_task_loop.py` in this chapter's source code provides a code implementation of the task loop agent. It demonstrates processing a list of files using the MCP filesystem server and Brave Search server. This example can be easily adapted to other task lists you may want an agent to execute.

## 9.3 Level 3: Multi-agent orchestration loops

Having established Level 2 task and research loops, we now turn to Level 3 meta loops. Recall from section 9.1 that meta loops shift control from code to an agent, placing the agent in charge of the core `decide`, `state`, and `plan` elements. In the orchestration subtype, a single orchestrator agent delegates work to specialized subagents, evaluates their results, and decides whether to loop again or finalize output.

Figure 9.6 illustrates the architecture of an orchestrator-controlled meta loop. The orchestrator maintains the global plan and state, dispatches individual tasks to worker agents via tool calls, and evaluates whether all outputs satisfy the goal.

![](./images/CH09_F06_Lanham4.png)

> Figure 9.6 This diagram illustrates the orchestrator agent loop workflow, showing how state and plans are accessed and managed, what decisions are made, and how tasks are delegated to worker agents.

The key difference between this architecture and a Level 2 loop is that the orchestrator itself is an LLM-driven agent. It reasons about which sub-task to pursue next, whether a worker's output is good enough, and whether the overall plan needs adjustment. This gives meta loops an adaptive capability that a hard-coded `for` loop cannot achieve.

Listing 9.7 shows the type definitions used to build the orchestration plan and decision models, followed by initializing the research and analysis worker agents, and finally initializing the orchestrator agent.

##### Listing 9.7 `08_orchestrator_loop.py` (Type definitions and agent initialization)

```python
class OrchestratorPlan(BaseModel):
   """The orchestrator's decomposition of a complex goal."""
   sub_tasks: list[SubTopic] = Field(default_factory=list)
   overall_strategy: str = ""
   current_focus: str = ""

class OrchestratorDecision(BaseModel):                        #1
   """Output from the orchestrator after evaluating progress."""
   next_action: str          # "delegate" | "re_plan" | "finalize"
   target_worker: str = ""   # which worker to delegate to
   task_description: str = ""
   reasoning: str = ""
   plan_updates: list[SubTopicUpdate] = []
   is_complete: bool = False

research_worker = Agent(                                      #2
   name="Research Worker",
   instructions="""You are a focused research worker.
You receive a specific research sub-task and execute it
thoroughly using your search tools. Return detailed findings
with sources. Do not deviate from the assigned sub-task.""",
   model="gpt-5.1",
   output_type=ResearchIteration,
)

analysis_worker = Agent(                                      #3
   name="Analysis Worker",
   instructions="""You are a data analysis worker.
You receive findings and data to analyze. Identify patterns,
contradictions, and gaps. Return a structured analysis with
confidence assessments.""",
   model="gpt-5.1",
   output_type=ResearchIteration,
)

orchestrator_agent = Agent(                                   #4
   name="Research Orchestrator",
   instructions="""
You are a research orchestrator managing a team of workers.
Your job is to decompose complex goals, delegate sub-tasks
to the right worker, evaluate their output, and decide
when the overall goal is satisfied.

Workers available:
- Research Worker: for searching and gathering information
- Analysis Worker: for analyzing and synthesizing findings

Each iteration, review the current state and plan, then decide:
1. "delegate" - assign a sub-task to a specific worker
2. "re_plan" - revise the plan based on new information
3. "finalize" - all sub-tasks complete, ready for synthesis

Always provide reasoning for your decision.
""",
   model="gpt-5.1",
   output_type=OrchestratorDecision,
)
```

**Annotations**:
- #1 Structured output returned by the orchestrator after each iteration to control the loop
- #2 A dedicated research worker agent with access to search tools
- #3 A dedicated analysis worker agent for synthesizing and evaluating research findings
- #4 The orchestrator agent controlling the meta loop, responsible for delegating tasks to worker agents

Listing 9.8 shows the implementation of the orchestrator meta loop. The orchestrator agent uses worker agents as tools, delegating work and collecting results through the OpenAI Agents SDK's handoff mechanism.

##### Listing 9.8 `08_orchestrator_loop.py` (Orchestrator meta loop)

```python
async def run_orchestrator_loop(                              #1
   goal: str, max_iterations: int = 15
) -> ResearchState:
   search_server = MCPServerStdio(
       name="Brave Search",
       params={
           "command": "npx",
           "args": ["-y", "@anthropic/brave-search-mcp"],
           "env": {"BRAVE_API_KEY": os.environ["BRAVE_API_KEY"]},
       },
   )
   async with search_server:
       workers = {                                           #2
           "Research Worker": research_worker.clone(
               mcp_servers=[search_server]
           ),
           "Analysis Worker": analysis_worker,
       }
       state = ResearchState(
           goal=goal, max_iterations=max_iterations,
           follow_up_questions=[goal],
       )
       plan = OrchestratorPlan()
       for iteration in range(max_iterations):               #3
           orch_input = dict(
               goal=state.goal,
               current_state=state.to_context(),
               plan=str(dict(
                   sub_tasks=[
                       dict(name=st.name, status=st.status,
                            notes=st.notes)
                       for st in plan.sub_tasks],
                   strategy=plan.overall_strategy,
                   focus=plan.current_focus,
               )),
               iteration=iteration + 1,
               max_iterations=max_iterations,
           )
           decision = (await Runner.run(
               orchestrator_agent, input=str(orch_input)
           )).final_output

           if decision.is_complete or \
              decision.next_action == "finalize":            #4
               state.status = "complete"
               break

           if decision.next_action == "delegate":            #5
               worker = workers.get(decision.target_worker)
               if worker:
                   worker_result = (await Runner.run(
                       worker, input=decision.task_description
                   )).final_output
                   state.findings.append(
                       worker_result.summary_of_findings
                   )
                   state.sources_consulted.extend(
                       worker_result.sources_used
                   )
                   apply_plan_updates(
                       state.plan, worker_result
                   )

           if decision.next_action == "re_plan":             #6
               for update in decision.plan_updates:
                   existing = {st.name: st
                               for st in plan.sub_tasks}
                   if update.name in existing:
                       existing[update.name].status = \
                           update.status
                   else:
                       plan.sub_tasks.append(SubTopic(
                           name=update.name,
                           status=update.status,
                           notes=update.notes,
                       ))

           state.iteration_count = iteration + 1
       return state
```

**Annotations**:
- #1 Main function that runs the orchestrator loop with MCP server configuration
- #2 Worker agents are stored in a dictionary for dynamic dispatch by the orchestrator.
- #3 The orchestrator iterates, deciding at each step what action should be taken next.
- #4 If the orchestrator determines the goal is complete, exit the loop.
- #5 When delegating tasks, the orchestrator routes work to the appropriate worker agent.
- #6 When re-planning, the orchestrator updates the global plan based on information gathered so far.

The orchestrator pattern is powerful because it separates strategic reasoning (which sub-task to pursue, whether re-planning is needed) from tactical execution (searching and analyzing). The orchestrator never touches search tools directly; it reasons about what needs to happen next and delegates the actual work. This mirrors how effective human managers work: they plan, delegate, and evaluate rather than completing every task themselves.

Notice that the orchestrator can re-plan dynamically mid-loop. If a worker's findings indicate that the original task breakdown was incomplete, the orchestrator can add new sub-tasks or reprioritize existing ones. This adaptability is what makes meta loops more capable than static Level 2 loops for complex, multi-dimensional goals—especially goals that may evolve as the orchestrator works through the problem.

##### Orchestrator overhead

Every decision made by the orchestrator requires an LLM call. In a 15-iteration loop, that adds 15 extra calls on top of the worker agent calls. For simple tasks where the task breakdown is already known ahead of time, a Level 2 loop with hard-coded task dispatch is cheaper and faster. Reserve the orchestrator pattern for goals where the decomposition itself is uncertain or the plan must evolve based on intermediate results.

## 9.4 Building collaborative agentic loops

The second subtype of Level 3 meta loops is collaboration, where multiple agents work together as equal peers rather than in a delegator-worker hierarchy. In a collaborative loop, agents share state and jointly decide when the goal is met. There is no single orchestrator; instead, agents take turns contributing, critiquing, and refining one another's work.

Figure 9.7 shows the architecture of a collaborative meta loop. Multiple agents share a common state object and loop through multiple rounds of contributions. A lightweight turn manager controls which agent acts next, while the agents themselves drive content generation and decide when to stop.

![](./images/CH09_F07_Lanham4.png)

> Figure 9.7 Component workflow of an agent-collaboration Level 3 meta-agentic loop

The collaboration pattern shines when diverse perspectives improve output quality. A common configuration is a "researcher–critic–synthesizer" triad: one agent generates research findings, another challenges and validates those findings, and the third weaves the validated findings into a coherent narrative. Every agent sees the full shared state, including other agents' contributions, so each round builds on collective progress rather than isolated work.

Typically, in this collaborative agentic loop pattern, agents follow a cycle where a contributor is followed by a critic (responsible for grounding, quality assurance, or critiquing another agent's work). More advanced patterns can evolve to let the agents themselves choose the next agent. This allows an agent to iteratively refine its own work before sending the results to a critic—essentially allowing a Level 2 agentic loop to exist inside a Level 3 collaborative meta loop.

Listings 9.9, 9.10, and 9.11 show a collaborative loop implemented using a turn-based rotation mechanism and a shared state object. There is a lot going on in the code, though we have already covered all of these concepts and patterns. We will start with Listing 9.9, which builds the typed models.

##### Listing 9.9 `09_collaboration_loop.py` (Collaboration meta loop)

```python
class Contribution(BaseModel):
   """A single agent's contribution to the shared state."""
   agent_name: str
   content: str
   critique: str = ""
   suggestions: list[str] = []
   agrees_goal_met: bool = False
   confidence: float = 0.0

class CollaborationState(BaseModel):
   """Shared state for a collaborative agent loop."""
   goal: str
   contributions: list[Contribution] = Field(
       default_factory=list
   )
   round_number: int = 0
   max_rounds: int = 5
   consensus_threshold: float = 0.8                          #1

   @property
   def has_consensus(self) -> bool:                           #2
       if len(self.contributions) < 2:
           return False
       recent = self.contributions[-3:]
       if not recent:
           return False
       agreeing = sum(1 for c in recent if c.agrees_goal_met)
       return agreeing / len(recent) >= self.consensus_threshold

   def recent_context(self, n: int = 6) -> str:
       recent = self.contributions[-n:]
       return str([
           dict(agent=c.agent_name, content=c.content[:500],
                critique=c.critique, agrees=c.agrees_goal_met)
           for c in recent
       ])
```

**Annotations**
- #1 Consensus threshold—the fraction of recently participating agents that must agree the goal has been met
- #2 Checks whether recent agents have reached consensus on goal satisfaction

Listing 9.10 shows the initialization of the researcher, synthesizer, and critic agents.

##### Listing 9.10 `09_collaboration_loop.py` (Agent initialization)

```python
researcher_agent = Agent(                                     #1
   name="Collaborative Researcher",
   instructions="""
You are a researcher in a collaborative team. Review the shared
state and previous contributions. Search for new information that
fills gaps identified by the critic or extends existing findings.

Return your findings as content, note any concerns as critique,
and suggest next steps for the team. Set agrees_goal_met to true
only if you believe the research goal is comprehensively answered.
""",
   model="gpt-5.1",
   output_type=Contribution,
)

critic_agent = Agent(                                         #2
   name="Collaborative Critic",
   instructions="""
You are a critic in a collaborative team. Review the shared state
and all contributions so far. Your job is to:
1. Identify weaknesses, gaps, or unsupported claims in findings
2. Challenge assumptions and flag contradictions
3. Suggest specific areas that need more research

Be constructive but rigorous. Set agrees_goal_met to true only
if you believe the collective findings are strong, well-sourced,
and comprehensive enough to answer the goal.
""",
   model="gpt-5.1",
   output_type=Contribution,
)

synthesizer_agent = Agent(                                    #3
   name="Collaborative Synthesizer",
   instructions="""
You are a synthesizer in a collaborative team. Review all
contributions and weave them into a coherent narrative. Resolve
contradictions flagged by the critic, integrate the researcher's
findings, and produce a unified summary.

Set agrees_goal_met to true if the synthesized output
comprehensively answers the research goal. Your confidence score
should reflect how complete and well-supported the synthesis is.
""",
   model="gpt-5.1",
   output_type=Contribution,
)
```

**Annotations**:
- #1 The researcher agent contributes new research findings to the shared state.
- #2 The critic agent challenges and validates the contributions of other agents.
- #3 The synthesizer agent weaves the individual contributions into a coherent narrative.

Finally, in Listing 9.11 we build the collaboration loop function, which controls the loop and executes each agent.

##### Listing 9.11 `09_collaboration_loop.py` (Collaboration meta loop)

```python
async def run_collaboration_loop(                             #1
   goal: str, max_rounds: int = 5
) -> CollaborationState:
   agents = [researcher_agent, critic_agent,
             synthesizer_agent]
   search_server = MCPServerStdio(
       name="Brave Search",
       params={
           "command": "npx",
           "args": ["-y", "@anthropic/brave-search-mcp"],
           "env": {"BRAVE_API_KEY": os.environ["BRAVE_API_KEY"]},
       },
   )
   async with search_server:
       agents[0] = researcher_agent.clone(                   #2
           mcp_servers=[search_server]
       )
       state = CollaborationState(
           goal=goal, max_rounds=max_rounds
       )
       agent_index = 0
       while (state.round_number < state.max_rounds
              and not state.has_consensus):                  #3
           current_agent = agents[agent_index % len(agents)]
           collab_input = dict(
               goal=state.goal,
               your_role=current_agent.name,
               round=state.round_number + 1,
               recent_contributions=state.recent_context(),
           )
           print(f"\nRound {state.round_number + 1}, "
                 f"Agent: {current_agent.name}")
           result = await Runner.run(
               current_agent, input=str(collab_input)
           )
           contribution = result.final_output
           contribution.agent_name = current_agent.name
           state.contributions.append(contribution)
           print(f"  Content: {contribution.content[:100]}...")
           print(f"  Agrees goal met: "
                 f"{contribution.agrees_goal_met}")

           agent_index += 1
           if agent_index % len(agents) == 0:                #4
               state.round_number += 1

       return state
```

**Annotations**
- #1 Main function running the collaboration loop, rotating agents in a round-robin fashion
- #2 Only the researcher needs search tools. The critic and synthesizer operate on existing research findings.
- #3 The loop continues until consensus is reached or the maximum number of rounds is hit.
- #4 A complete round finishes once every agent has made one contribution.

For tasks that benefit from adversarial validation, the collaboration pattern produces higher-quality output than single-agent loops. The critic catches unsupported claims and factual gaps that a lone research agent might overlook. The synthesizer resolves contradictions surfaced during the back-and-forth between the researcher and critic. Each round refines the collective understanding further.

##### Collaboration vs. orchestration: When to use which

Use orchestration when a goal naturally decomposes into independent sub-tasks that can be assigned to different specialized agents. Use collaboration when sub-tasks are interdependent and multiple perspectives are needed to refine the outcome together. Research synthesis, document review, and strategic analysis are natural fits for collaboration. Data pipelines, parallel search, and batch transformations are better suited to orchestration. When in doubt, start with orchestration (as it is easier to debug) and upgrade to collaboration only when output quality demands adversarial review.

Deciding between collaboration and orchestration depends on the specific use case. For straightforward batch tasks, orchestration works well. For tasks requiring stronger adversarial review, use collaboration.

## 9.5 Exercises

Use the following exercises to deepen your understanding of this chapter:

### Exercise 1: Build a basic research loop.

**Objective**: Implement a minimal agentic loop that iterates around follow-up questions.

**Tasks**:

1. Create `exercise1_basic_loop.py` using `ResearchState` from Listing 9.1 and `ResearchIteration` from Listing 9.3.
2. Define a research agent using the instructions from Listing 9.4, but replace MCP with a `@function_tool` search tool (searching a local list of facts similar to Chapter 7).
3. Set `max_iterations=5` and use a goal of your choice as the initial goal for the loop. Your chosen goal will be guided by the tools/MCP server you use—for instance, if you use a web search MCP server, your goal can be to find information about X.
4. Run the loop and print the iteration count, number of findings, and final status.

**Estimated time**: 15 minutes

### Exercise 2: Add termination conditions.

**Objective**: Add layered termination conditions to the loop.

**Tasks**:

1. Copy your file to `exercise2_termination.py`.
2. Add a confidence threshold: terminate the loop if the agent's confidence exceeds 0.85.
3. Add stagnation detection: terminate the loop if there is more than 80% word overlap between two consecutive findings.
4. Run and compare behavior against Exercise 1.

**Estimated time**: 12 minutes

### Exercise 3: Build a task loop with retry logic.

**Objective**: Process a batch of task items using retry logic.

**Tasks**:

1. Create `exercise3_task_loop.py` using `TaskState` from Listing 9.6.
2. Define five task items (using simple text transformation tasks).
3. Use a `@function_tool` that randomly fails 30% of the time to simulate transient errors. This behavior can simulate any type of error.
4. Set `max_retries=3` and run the loop. Print the final completion rate and any permanently failed items.

**Estimated time**: 15 minutes

**Exercise 4: Implement parallel task processing.**

**Objective**: Speed up task processing through parallel iterations.

**Tasks**:

1. Copy Exercise 3 to `exercise4_parallel.py`.
2. Implement batch processing with `batch_size=3` using the `asyncio.gather` parallel pattern from Listing 9.9.
3. Run both the sequential version (Exercise 3) and the parallel version. Compare total execution time and completion rate.
4. Add a comment explaining the speedup factor.

**Estimated time**: 15 minutes

### Exercise 5: Build an orchestrator meta loop.

**Objective**: Implement a Level 3 orchestrator loop with multiple worker agents.

**Tasks**:

1. Create `exercise5_orchestrator.py` using the orchestration pattern from Listings 9.7 and 9.8.
2. Define two worker agents: a research worker agent with a `@function_tool` search tool, and an analysis worker agent.
3. Run the orchestrator loop on a multi-dimensional goal (e.g., "Compare the environmental impact and cost-effectiveness of solar and wind power for residential use").
4. Print the orchestrator's decision at each iteration along with the final aggregated research results.

**Estimated time**: 20 minutes

### Exercise 6: Build a collaboration loop.

**Objective**: Implement a collaboration loop featuring researcher, critic, and synthesizer agents.

**Tasks**:

1. Create `exercise6_collaboration.py` using the collaboration pattern from Listing 9.9.
2. Use a `@function_tool` search tool for the researcher agent.
3. Run the loop with `max_rounds=3` on a topic suited for adversarial review (e.g., "What are the risks and benefits of AI-generated code in production systems?").
4. Print each agent's contribution and track whether consensus is reached.
5. Compare the final output quality against a single-agent research loop on the same topic.

**Estimated time**: 20 minutes

## Summary

* An agentic loop is the core iterative engine driving research agents, task agents, and any agent that must iterate toward a goal rather than answering in a single pass.
* Every agentic loop rests on three pillars: goal (what to achieve), iteration strategy (what happens on each cycle), and termination conditions (when to stop). All three must be explicit in your design.
* State accumulators pass context across iterations. As the loop progresses, you can manage context window usage by truncating, summarizing, or compressing earlier findings to control what the agent sees on each cycle.
* Strongly typed iteration outputs (Pydantic models) are non-negotiable for looping agents. Loop controllers rely on structured data—such as follow-up questions, goal-satisfaction flags, and confidence scores—to manage control flow.
* Termination conditions should be layered: hard iteration limits (safety guard), budget limits (cost control), goal satisfaction (ideal exit), quality thresholds (evaluator-driven), and stagnation detection (diminishing returns).
* MCP servers give looping agents dynamic tool discovery, enabling them to search the web, access filesystems, and call external services without hard-coding `@function_tool` wrappers. Using `MCPServerStdio` with async context managers ensures clean lifecycle management.
* Deep research loops iterate via "search–loop–synthesize," accumulating findings and generating follow-up questions. Once the loop completes, use a separate synthesis agent to organize findings into a polished report.
* Repetitive task loops handle transient failures in work queues through retry logic. Explicitly track completed, failed, and pending items, and feed previous errors back to the agent on retries.
* Parallel iteration using `asyncio.gather` can substantially speed up processing of independent task items, though you should watch rate limits and verify task independence before enabling it.
* Adaptive iteration budgets allow an agent to estimate and request iteration counts based on task complexity while respecting developer-set hard caps.
* Never deploy an agentic loop without both a hard iteration limit and a cost cap. An unconstrained loop is a production incident waiting to happen.