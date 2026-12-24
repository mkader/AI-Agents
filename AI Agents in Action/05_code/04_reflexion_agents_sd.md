```mermiad
sequenceDiagram
    autonumber
    participant Main as main()
    participant Runner as Runner
    participant Solver as TimeTravelerReflexion Agent
    participant Critic as TimeTravelCritic Agent
    participant LLM as Azure OpenAI (gpt-4.1)

    Main->>Main: feedback_hint = ""

    loop attempt_no = 1 to MAX_ATTEMPTS (5)
        rect
            Note over Main,LLM: Step 1: Solve with Current Hint Context
            Main->>Runner: await Runner.run(solver, input=problem, context=feedback_hint)
            activate Runner
            Runner->>Solver: Call get_reflexion_solver_instructions(run_context, solver)
            Solver-->>Runner: Base instructions + "\nHINT:\n" + feedback_hint
            Runner->>LLM: Send dynamic instructions + problem
            activate LLM
            LLM-->>Runner: Step-by-step solution
            deactivate LLM
            Runner-->>Main: result (final_output)
            deactivate Runner
            Main->>Main: answer = result.final_output.strip()<br/>print(Attempt attempt_no)
        end

        Note over Main: Step 2: Check Correctness<br/>("26" in answer) AND ("yes" or "correct" in answer.lower())

        alt solved == True
            Main->>Main: print("Solution accepted.") & break loop
        else solved == False
            rect
                Note over Main,LLM: Step 3: Critique & Generate Feedback Hint
                Main->>Main: Build feedback_prompt (answer + TARGET_DAYS)
                Main->>Runner: await Runner.run(critic, input=feedback_prompt)
                activate Runner
                Runner->>Critic: Load critic instructions & model
                Critic-->>Runner: Agent configuration
                Runner->>LLM: Send critic instructions + feedback_prompt
                activate LLM
                LLM-->>Runner: Error explanation + concise hint
                deactivate LLM
                Runner-->>Main: feedback_resp (final_output)
                deactivate Runner
                Main->>Main: hint = feedback_resp.final_output.strip()<br/>print(Feedback)<br/>feedback_hint = hint
            end
        end
    end

    opt All 5 attempts exhausted (for-else)
        Main->>Main: print("Max attempts reached without a correct solution.")
    end
```
