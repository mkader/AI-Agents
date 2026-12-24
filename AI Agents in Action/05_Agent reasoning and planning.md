## Understanding LLM reasoning and planning
* Reasoning, for an LLM, involves two distinct cognitive operations.
  * Decomposition is breaking a problem into smaller subproblems (what are the pieces of this task). 
  * Planning is choosing the sequence, dependencies, and approach for solving those subproblems (in what order, with what tools, and how the pieces connect).

* Both operations are necessary, and they can fail independently.
  * An agent can decompose a task correctly and then plan badly, or plan correctly over a poor decom position, and the resulting failure looks different in each case.

* Figure 5.1 compares an LLM without reasoning infrastructure (top) and one with extended reasoning for a complex question.

  <img width="450" height="400" alt="image" src="https://github.com/user-attachments/assets/73540bc8-e918-42fc-8bfd-80f509ad90dc" />

* Two patterns: chain-of-thought (CoT) and reasoning-acting-observing (ReAct). 
  * CoT structures reasoning into a single linear pass.
    * The model produces intermediate steps in its output before committing to a final answer.
    * This works well when the problem can be solved through staged inference without external information.
    * Modern reasoning models are themselves trained on CoT traces, so CoT prompting on a reasoning model is closer to reinforcing a learned pattern than introducing a new one.
  * ReAct introduces a feedback loop.
    * The agent interleaves reasoning steps, tool actions, and observations of the results, allowing it to incorporate new information into subsequent reasoning.
    * ReAct is the structural foundation of most production agents and most multi-agent systems, because it is the pattern that connects internal deliberation to external action.

### Chain-of-thought reasoning (CoT)
* Chain-of-thought (CoT) prompting guides an LLM to reason through a problem step by step instead of jumping straight to the answer.
  * In a CoT approach, the model generates a sequence of intermediate reasoning steps (a “chain of thought”) before producing the final answer.
  * This process effectively lets the LLM solve complex tasks by breaking them down, significantly improving performance on complex goals common to agents.

* In CoT prompting, we provide the LLM with examples of how it should reason.
  *  The correct answer is 26 days, but you may get answers of 6, 13, or 27 days depending on the model you choose.  
    ```
    # base time travel problem
    In a sci-fi film, Alex is a time traveler who decides to go back in time
    to witness a famous historical event that took place 100 years ago,
    which lasted for 10 days. He arrives three days before the event starts.
    However, after spending six days in the past, he jumps forward in time
    by 50 years and stays there for 20 days. Then, he travels back to
    witness the end of the end. 
    How many days does Alex spend in the past before he sees the end of the event?
    ```  
  * ChatGPT, selecting either a non-reasoning or a reasoning model, and entering the example prompts shown next.
    
    <img width="450" height="350" alt="image" src="https://github.com/user-attachments/assets/2d1400f2-da16-490d-852f-907251d25c9e" />

  * Gemini
    
    <img width="450" height="250" alt="image" src="https://github.com/user-attachments/assets/660ac6df-83f7-49f8-8843-5c533965119b" />

* use a CoT prompt strategy to help the model reason by defining the thought process within the prompt.
  * The following listing shows the addition of the CoT reasoning that we instruct to use to solve this type of problem.
    ```
    Listing 5.2 01_demonstrating_CoT_reasoning.md (continued)
    #With reasoning - append to prompt
    CoT Reasoning Strategy
    Step 1: Define present day as Year 0, past as negative years.
    Step 2: Map traveler's journey: where he goes and how long stays.
    Step 3: Identify which time periods count as "in the past." from the 
    travelers perspective.
    Step 4: Track days spent during each visit to past time periods.
    Step 5: Add up all days spent in past before event ends.
    Step 6: Verify calculation includes all past time, excludes present/future time.
    ```
    
  <img width="250" height="350" alt="image" src="https://github.com/user-attachments/assets/c881d46f-add9-48fa-a22e-8429c9c9824a" />

* Adding the reusable CoT thought process and steps to the prompt gives the LLM the steps to solve the problem.
* In most cases, adding the CoT will help provide the correct answer, but some models may still struggle.
  * When a model struggles with this, don’t assume the CoT is broken; instead, the steps likely need to be adjusted to fit your specific model’s grammar and style.
 
* As the figure indicates, when using CoT prompting, the LLM will output each thought or step in the process.

  <img width="550" height="400" alt="image" src="https://github.com/user-attachments/assets/f7d40014-6e9b-4463-bb37-c39fbe1617a3" />

* Benefit - the ability to check the LLM’s thought process, ensure that the LLM reasons and plans as expected, and structure that thought process. 
  * Disadvantages - additional token usage, higher latency, and more output.

### Reasoning, acting, observing: The ReAct paradigm (ReAct)
* While CoT keeps the reasoning entirely internal, the ReAct paradigm alternates between reasoning and taking actions in an interactive loop.
  * The model interleaves thought steps (NL reasoning about what to do) with action steps (commands to use an external tool or to query an API).
  * After each action, the model observes the result, updates its reasoning based on that feedback, and continues the cycle.

* The feedback loop is what makes ReAct meaningfully different from CoT, not the presence of tool calls.
  * A single CoT pass with a tool call inserted somewhere is still a single pass.
  * ReAct is a closed loop in which each observation feeds into the next reasoning step, which lets the agent recover from wrong moves, incorporate new information, and adapt its plan mid-task.

* Figure 5.3 shows the ReAct pattern as a sequence diagram of the reason, act, and observe stages.
  * The diagram makes the external orchestration visible, which is worth attending to because it is the part of the pattern that determines how the agent behaves in practice.

  <img width="400" height="400" alt="image" src="https://github.com/user-attachments/assets/2fc77d9e-adcb-4551-8828-18f6ff28725a" />

* In the figure, a query is sent to an agent/assistant, which begins a process loop.
  * First, the assistant reasons through the steps needed to answer the query.
  * After building this thought/step plan, the assistant executes a tool/MCP call and observes the results.
  * If the assistant determines that the goal is complete, the loop stops and outputs a final reply.
  * If not, the assistant reasons through the current step plan and either continues with the plan or creates a new thought/step plan and continues the loop.

* This is the same process that many reasoning LLMs use to solve tasks.

### Planning with LLMs
* Planning means the model develops a strategic outline or plan of action before or during the execution of thoughts/steps.
  * The LLM/agent plans over a longer horizon and considers multiple CoT/ReAct execution loops.

* Planning patterns differ from CoT and ReAct in where the agent’s view of the problem lives.
  * CoT handles one query with a linear reasoning chain inside a single forward pass.
  * ReAct decides actions one step at a time, with each decision based on the most recent observation rather than a longer view.

* Planning patterns produce an explicit plan—stored outside the model in memory, a scratchpad, or the conversation context—that the agent reads on each step to coordinate work toward the overall objective.

* LLMs are very capable of building plans given a query or goal.
  * They can execute that plan using tools and observe the results, not unlike the ReAct paradigm we just observed.
  * Demo to build a plan for a desired goal
    
  <img width="400" height="150" alt="image" src="https://github.com/user-attachments/assets/ec3a5e46-8954-48ef-9176-a654e9e218fc" />

* For example, we started with this itinerary (plan) in San Francisco but realized that the Exploratorium was closed on the first day and that no startups were available to tour.
  * Given this new information, we entered our updated itinerary into a foundational LLM and asked it to revise the plan.

  <img width="450" height="200" alt="image" src="https://github.com/user-attachments/assets/8eb7acc2-d7bb-4a09-9a21-ecd4ffa630cd" />

## Instructing agents to reason and plan
### Applying CoT to an agent
*  In this example, we give the agent a role and simple step-by-step instructions for thinking through the problem
  
  <img width="500" height="400" alt="image" src="https://github.com/user-attachments/assets/0490ac11-bfc2-4590-a1cb-f950d2b281bc" />
  
* 00_CoT_agent.py - [code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/05_code/00_CoT_agent.py)

### Implementing ReAct with agents
* The ReAct pattern interleaves three steps: reasoning about what to do, acting through a tool call, and observing the result before reasoning again.
  * The agent needs access to tools so the act step has something to invoke, and the observation step has something  to interpret.
  * Listing 5.6 shows an updated simple agent that uses ReAct, with a couple of additional tools

<img width="721" height="807" alt="image" src="https://github.com/user-attachments/assets/dc99c646-0f1a-4382-8815-c7f838388bea" />

* See the agent instructions use a ReAct-style thinking pattern to get the agent to use the tools (act), observe the output, and reason again after each tool call.
  * Not using the step-by-step thought process the agent undertakes. this can be addressed later

* 01_ReAct_agent.py - [code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/05_code/01_ReAct_agent.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/05_code/01_ReAct_agent_sd.md)

    <img width="650" height="200" alt="image" src="https://github.com/user-attachments/assets/a9b6bd2d-9951-4abf-936a-c4f240fb9143" />

## Advanced reasoning patterns with agents
### Tree-of-thought (ToT)
* Tree-of-thought (ToT) is a deliberate search procedure over candidate reasoning paths, not a reasoning framework in the same sense as CoT.
  * Where CoT produces a single linear chain of intermediate steps, ToT explores multiple branches, evaluates them, prunes unpromising ones, and backtracks when a line of reasoning fails.

* ToT is helpful for problems where strategic exploration matters more than depth on any single path.
  * Planning tasks, puzzles, and games that require multiple moves are the canonical fits.

* ToT cannot be fully invoked through a single prompt the way CoT can.
* The branching and evaluation parts can be approximated by prompting a model to generate several candidate thoughts and then scoring them, but the pruning and backtracking that define ToT are handled by external orchestration code.
* Frameworks like LangGraph and custom implementations are the typical way to run ToT in production.

* Figure 5.4 demonstrates a first-step implementation of this pattern.
  1. The agent generates several initial thoughts or possible solution steps for the  given problem, forming the first level of a thought tree.
  2. For each candidate thought, the agent expands it by thinking through the next step, thereby growing multiple branches of reasoning in parallel.
  3. After expanding to a certain depth or number of steps, the agent (or a heuristic) evaluates the partial solutions at the leaf of each branch.
    * This evaluation might estimate how likely that branch is to lead to a correct solution.
    * For example, the model could be prompted to score each branch as “promising” or “unlikely” to reach the goal.
  4. Based on these evaluations, the algorithm prunes the low-potential branches and selects the most promising branch(es) to continue expanding.
    * The process then iterates: expansion followed by evaluation and pruning.
  5. The search terminates when a satisfactory solution is found on one of the branches or when a maximum search depth is reached, in which case the best-scoring solution among the explored thoughts is chosen as the final answer.

  <img width="550" height="450" alt="image" src="https://github.com/user-attachments/assets/61ab6ad1-4104-40d2-8a85-b23f3b664f87" />

* The listing shows only a partial implementation of the ToT reasoning pattern, and it is easy to see how complex this approach can be.
  * Each thought step also requires  multiple evaluations for each branch being considered.
  * Even for simple problems, this reasoning strategy can consume many tokens and take time to evaluate each path.
    
  <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/aee2cef7-3a25-4345-a225-71d2574f1268" />

* 03_ToT_agents.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/05_code/03_ToT_agents.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/05_code/03_ToT_agents_sd.md)

  * SD Phase 1 (3 sequential calls): Awaits Runner.run(generator, ...) inside a loop to collect 3 candidate first steps.
  * SD Phase 2 (3 to 6 sequential calls): For each thought, awaits Runner.run(evaluator, ...).
  * Only if the response contains "promising" does it make a follow-up call to generator to expand that branch by one step.

### Reflexion
* Reflexion is a self-critique pattern in which the agent evaluates its own output, generates feedback on what went wrong, and tries again, incorporating that feedback into its context (figure 5.5).
  * The critique might be a hint, an error analysis, or a specific suggestion for the next attempt.
  * The improvement across attempts comes from the model conditioning on a richer context, not from any actual learning, since no model weights are updated

* Reflexion is generally cheaper than ToT because it explores one path at a time with iterative refinement rather than maintaining multiple branches in parallel.
  * The tradeoff against ToT is depth versus breadth: Reflexion goes deeper on one path through revision, while ToT explores more widely across multiple paths.

* The process in the figure demonstrates an abstract implementation of Reflexion.
  * In practice, several steps would be implemented by a generative and a critic agent, with some deterministic code to check hard limits such as retries or even the final output.

<img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/3e98fff1-a159-4d14-939f-742bd30794f3" />

* The code will be used to attempt to solve the difficult time travel problem considered in listing 5.1

  <img width="250" height="450" alt="image" src="https://github.com/user-attachments/assets/f7231141-dcce-4a97-baef-117c0a02f222" />

* In this example, we see a solver–critic agent flow in which the solver agent attempts to solve the problem, and the critic agent, knowing the answer, critiques it and provides feedback after each solution attempt.
  * This feedback is then fed into the solver agent’s instructions through context that can be populated each time the agent runs, using dynamic instructions.

* Ideally, using the Reflexion strategy for reasoning, planning, and evaluation through feedback allows the base solver agent to improve over time.
  * Shortcoming - it requires understanding the correct solution to provide feed back.
    * Extensive collection of similar problems, you can solve a couple using Reflexion and then populate the feedback hints in memory/storage to solve all the problems in the collection.
   
* 04_reflexion_agents.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/05_code/04_reflexion_agents.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/05_code/04_reflexion_agents_sd.md)

 * Reflexion (Solve → Check → Critique → Retry with Hint) loop: Flow Summary
  * Dynamic Context Injection: solver uses get_reflexion_solver_instructions(...) via RunContextWrapper[str]. On each retry, Runner.run(...) injects the previous critic output into the solver's system prompt under HINT:.
  * Feedback Loop (up to 5 attempts): Each failed attempt triggers a second LLM call (TimeTravelCritic) to explain the mistake and generate a concise hint, overwriting feedback_hint for the next attempt (only the most recent hint is kept, not cumulative history).
  * Exit Paths: Breaks early when solved == True, or runs the for ... else block after 5 failed attempts.

### Selecting the right pattern for your agent

<img width="600" height="250" alt="image" src="https://github.com/user-attachments/assets/b0f642d4-fef6-4fb5-874c-24aac76f89ec" />

## Utilizing the sequential thinking MCP server
### Unchaining the sequential thinking server
* The sequential thinking server exposes a single tool for the agent to use for reasoning and planning.
 * Understand how it works. Listing 5.9 is a basic implementation that establishes an ST server and attaches an agent.
 * This code outputs the list of tools from the MCP server and the tools the agent can see or use.

<img width="350" height="400" alt="image" src="https://github.com/user-attachments/assets/bfe5d39d-bfbf-43af-93ed-1278da14e357" />

* Agents have an internal tool called multi_tool_use.parallel, which allows them to run multiple tools in parallel.

 <img width="950" height="300" alt="image" src="https://github.com/user-attachments/assets/6229ec0a-dabe-44d0-8efb-7409316282cc" />

* 05_sequential_thinking_agent.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/05_code/05_sequential_thinking_agent.py)
  
### Revisiting time travel problems with sequential thinking

<img width="250" height="400" alt="image" src="https://github.com/user-attachments/assets/f1061397-1558-4b41-8a25-d1a2fb484639" />

*  06_time_travel_agent.py- [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/05_code/06_time_travel_agent.py)
* trace
 <img width="550" height="400" alt="image" src="https://github.com/user-attachments/assets/60563c22-6f50-44f8-9fb1-3c833befca60" />

### Advanced reasoning with sequential thinking
* The sequential thinking server allows you to combine different reasoning patterns and helps you keep track of how each works with the agent.
 * Combine all the reasoning patterns: CoT for planning, ReAct and ToT for plan execution and evaluation, and Reflexion for feedback so that the agent derives the right plan to solve the problem.
 * Listing 5.12 shows how these reasoning strategies can be combined.
 
* Wen you run this code example, expect it to take a while and consume a fair number of tokens.
 * This is because we added both ToT and Reflexion reasoning strategies, which are computationally expensive and token heavy.

<img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/26c50e86-a769-4f05-9c71-9fb64ed64494" />

* Again, this combination of strategies may not work well for all use cases.
 * First, applying Reflexion requires knowing the correct answer, which may not always be practical.

```
Listing 5.13 Agent instructions with example problem and generated plan
You are a time travel assistant. 
You have tools 'travel_back' and 'travel_forward' to perform time jumps. 
First, think step-by-step about the problem to devise a plan.
You must use the tools to calculate dates. 
After using a tool, reflect on the result and continue reasoning.
Example Problem:
In a sci-fi film…
Plan & Calculation:
1. Start year: 2050.  
2. Jump back 125 years ⟹ 1925 (arrive 3 days before the event).  
3. Spend 6 days in 1925 (3 days pre-event + first 3 days of the 10-day 
event).  
4. Jump forward 50 years ⟹ 1975.  
5. Spend 20 days in 1975.  
6. Jump back 50 years to 1925, arriving exactly at the event's final moment 
and witnessing its end.
Total days Alex actually lives through in the past before seeing the event's 
end:
• First stint: 6 days  
• Second stint: 20 days
Total = 6 + 20 = 26 days.
Answer: Alex spends 26 days in the past before he sees the end of the event
```

* 07_time_travel_agent_solution.py - [code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/05_code/07_time_travel_agent_solution.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/05_code/07_time_travel_agent_solution_sd.md)

<img width="600" height="200" alt="image" src="https://github.com/user-attachments/assets/ddc49d6d-d006-4611-85e8-242304bd6da1" />


