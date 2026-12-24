import asyncio, os

from agents import Agent, Runner, OpenAIChatCompletionsModel

from dotenv import load_dotenv
from openai import AsyncAzureOpenAI

load_dotenv()

azure_client = AsyncAzureOpenAI(
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME_LLM"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT_LLM"],
    api_version="2025-03-01-preview",
)

azure_llm_model = OpenAIChatCompletionsModel(
    model="gpt-4.1",
    openai_client=azure_client,
)

llm_model = azure_llm_model #gemini_llm_model

# Agent for generating next-step thoughts
generator = Agent(
    name="ToT-Generator",
    instructions="Given the current situation, brainstorm a possible next step or action to reach the goal.",
    model=llm_model
)
# Agent for evaluating partial solutions
evaluator = Agent(
    name="ToT-Evaluator",
    instructions="Assess how likely the proposed plan will solve the problem. Respond with 'promising' or 'unlikely'.",
    model=llm_model
)

problem = """
You need to reach the year 1800 from 2025 using a time machine
that can jump either -100 or -30 years.
"""

async def main():
    # Generate initial thought candidates
    initial_thoughts = []
    for i in range(3):
        resp = await Runner.run(
            generator, input=f"Problem: {problem}\nThink of a first step."
        )
        initial_thoughts.append(resp.final_output.strip())

    print("Initial thoughts:", initial_thoughts)
    # Evaluate and expand each thought (one iteration of BFS expansion)
    promising_branches = []
    for thought in initial_thoughts:
        eval_resp = await Runner.run(
            evaluator, input=f"Plan: {thought}\nIs this promising?"
        )
        print(f"Evaluation for thought '{thought}':", eval_resp.final_output.strip())
        if "promising" in eval_resp.final_output.lower():
            # Expand this thought with a second step
            next_step = await Runner.run(
                generator, input=f"Current idea: {thought}\nNext step?"
            )
            print(f"Next step for thought '{thought}':", next_step.final_output.strip())
            promising_branches.append(f"{thought} -> {next_step.final_output.strip()}")

    print("Initial thought candidates:", initial_thoughts)
    print(
        "Expanded promising branch:",
        promising_branches[0] if promising_branches else "None",
    )

if __name__ == "__main__":
    asyncio.run(main())

'''

Initial thoughts: ['First step:  \nSet the time machine to jump **-100 years** from 2025.  \n(This will take you to the year **1925**.)', 'First step:  \nSet the time machine to jump -100 years. You will arrive in the year 1925.', 'Sure! Since you want to get from 2025 to 1800, and your time machine can jump either **-100** or **-30** years:\n\n**A good first step is to set the time machine to jump -100 years.**\n\n**Calculation:**  \n2025 - 100 = **1925**\n\n**Result:**  \nYou arrive in **1925**, which gets you closer to your goal of 1800.']
============================================================================
Evaluation for thought 'First step:  
Set the time machine to jump **-100 years** from 2025.  
(This will take you to the year **1925**.)': promising
============================================================================
Next step for thought 'First step:  
Set the time machine to jump **-100 years** from 2025.  
(This will take you to the year **1925**.)': Great! Now that you've arrived in **1925**, a logical next step is:

**Second step:**  
**Blend in with local culture and gather historical context.**  
- Obtain period-appropriate clothing and currency.
- Spend some time observing and interacting to understand the social, political, and economic climate of 1925.
- Identify key events or locations that may be important for your overall mission.

*(If you have a specific goal in mind—e.g., meet a historical figure, recover an artifact, influence an event—consider making contact with relevant individuals or traveling to pivotal sites.)*
============================================================================
Evaluation for thought 'First step:  
Set the time machine to jump -100 years. You will arrive in the year 1925.': Unlikely
============================================================================
Evaluation for thought 'Sure! Since you want to get from 2025 to 1800, and your time machine can jump either **-100** or **-30** years:

**A good first step is to set the time machine to jump -100 years.**

**Calculation:**  
2025 - 100 = **1925**

**Result:**  
You arrive in **1925**, which gets you closer to your goal of 1800.': Promising
============================================================================
Next step for thought 'Sure! Since you want to get from 2025 to 1800, and your time machine can jump either **-100** or **-30** years:

**A good first step is to set the time machine to jump -100 years.**

**Calculation:**  
2025 - 100 = **1925**

**Result:**  
You arrive in **1925**, which gets you closer to your goal of 1800.': Great! You're now in **1925** and your goal is **1800**. Remember, you can jump either **-100** or **-30** years per move.

Let’s look at your options:

- From **1925,** a **-100** year jump lands you in **1825**  
    (1925 - 100 = **1825**)
- From **1825,** a **-30** year jump lands you in **1795**  
    (1825 - 30 = **1795**)

This gets you **past** your goal of 1800, but you want to land **on** 1800 if possible.

Let’s try another sequence:

### Option 1 (all -100 jumps until you can't):

1. 2025 → **-100** → 1925  
2. 1925 → **-100** → 1825  
3. 1825 → **-30** → 1795  

You land at 1795 (5 years before), not exactly 1800.

---

### Option 2 (try a different combo of jumps):

After you jump to **1925**, try taking:

- **1925 → -30 → 1895**  
- **1895 → -100 → 1795**  
or  
- **1895 → -30 → 1865**, but this overshoots.

Neither gets you exactly to 1800.

---

### Option 3 (Sequence to land on 1800)
Let’s check if there's a way to **land exactly on 1800**.

Let’s solve:  
2025 - 100*a - 30*b = 1800, where a and b are whole numbers.

2025 - 1800 = 225 = 100a + 30b

Try a=2:  
100*2 = 200; thus, 225 - 200 = 25; 30 doesn’t divide into 25 evenly.  

Try a=1:  
100*1 = 100; thus, 225 - 100 = 125; 30 doesn’t divide into 125 evenly.

Try a=0:  
225/30 = 7.5, not a whole number.

Try a=0, b=7:  
30*7 = 210; remainder is 15.

Try a=1, b=4:  
100 + 30*4 = 100 + 120 = 220 (off by 5).

Try a=2, b=0:  
100*2=200; remainder is 25.

Is it possible?  
225 = 100a + 30b  
Let’s check:

225 - 30b = 100a

Try b=5:  
225-150=75 (not divisible by 100)

b=2:  
225-60=165 (not divisible by 100)

It seems there is **no integer solution** that lands you exactly on 1800.

---

## Conclusion:

**You cannot land exactly on 1800 using only -100 and -30 year jumps, starting from 2025. The closest you can get is 1795 or 1825.**

### Next Step:

From **1925**, your best next step is:

**Jump -100 years:**  
**1925 - 100 = 1825**

After arriving in 1825,  
You can jump -30 years:  
**1825 - 30 = 1795**

So the next steps:

1. Jump -100 years to 1825.
2. Jump -30 years to 1795.

If you are required to land exactly on 1800, you'll need a different jump size option.  
But if "as close as possible" is OK, 1795 is your next achievable stop.

**Do you want to jump to 1825, then 1795? Or do you have alternate jump options?**
============================================================================
Initial thought candidates: ['First step:  \nSet the time machine to jump **-100 years** from 2025.  \n(This will take you to the year **1925**.)', 'First step:  \nSet the time machine to jump -100 years. You will arrive in the year 1925.', 'Sure! Since you want to get from 2025 to 1800, and your time machine can jump either **-100** or **-30** years:\n\n**A good first step is to set the time machine to jump -100 years.**\n\n**Calculation:**  \n2025 - 100 = **1925**\n\n**Result:**  \nYou arrive in **1925**, which gets you closer to your goal of 1800.']
============================================================================
Expanded promising branch: First step:  
Set the time machine to jump **-100 years** from 2025.  
(This will take you to the year **1925**.) -> Great! Now that you've arrived in **1925**, a logical next step is:

**Second step:**  
**Blend in with local culture and gather historical context.**  
- Obtain period-appropriate clothing and currency.
- Spend some time observing and interacting to understand the social, political, and economic climate of 1925.
- Identify key events or locations that may be important for your overall mission.

*(If you have a specific goal in mind—e.g., meet a historical figure, recover an artifact, influence an event—consider making contact with relevant individuals or traveling to pivotal sites.)*
'''
