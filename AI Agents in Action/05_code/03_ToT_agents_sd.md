```mermaid
sequenceDiagram
    autonumber
    participant Main as main()
    participant Runner as Runner
    participant Gen as ToT-Generator Agent
    participant Eval as ToT-Evaluator Agent
    participant LLM as Azure OpenAI (gpt-4.1)

    rect 
        Note over Main,LLM: Phase 1: Generate Initial Thought Candidates
        loop 3 times (i = 0..2)
            Main->>Runner: await Runner.run(generator, "Problem: ... Think of a first step.")
            activate Runner
            Runner->>Gen: Execute with generator instructions
            activate Gen
            Gen->>LLM: Chat completion request
            activate LLM
            LLM-->>Gen: Candidate first step
            deactivate LLM
            Gen-->>Runner: final_output
            deactivate Gen
            Runner-->>Main: resp
            deactivate Runner
            Main->>Main: initial_thoughts.append(resp.final_output.strip())
        end
    end

    rect 
        Note over Main,LLM: Phase 2: Evaluate & Expand (1 BFS Iteration)
        loop For each thought in initial_thoughts
            Main->>Runner: await Runner.run(evaluator, "Plan: {thought} Is this promising?")
            activate Runner
            Runner->>Eval: Execute with evaluator instructions
            activate Eval
            Eval->>LLM: Chat completion request
            activate LLM
            LLM-->>Eval: "promising" or "unlikely"
            deactivate LLM
            Eval-->>Runner: final_output
            deactivate Eval
            Runner-->>Main: eval_resp
            deactivate Runner

            alt "promising" in eval_resp.final_output.lower()
                Main->>Runner: await Runner.run(generator, "Current idea: {thought} Next step?")
                activate Runner
                Runner->>Gen: Execute with generator instructions
                activate Gen
                Gen->>LLM: Chat completion request
                activate LLM
                LLM-->>Gen: Generated next step
                deactivate LLM
                Gen-->>Runner: final_output
                deactivate Gen
                Runner-->>Main: next_step
                deactivate Runner
                Main->>Main: promising_branches.append("{thought} -> {next_step}")
            else "unlikely"
                Main->>Main: Skip expansion for this branch
            end
        end
    end

    Note over Main: Phase 3: Output Results - Initial thought, Expanded promising branch
```
