import asyncio, os

from agents import Agent, Runner, OpenAIChatCompletionsModel, RunContextWrapper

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

def get_reflexion_solver_instructions(run_context: RunContextWrapper[str], agent: Agent[str]) -> str:
    """Generate instructions for the reflexion solver agent."""
    instructions = (
        "You are a time-travel expert. Solve the problem step by step "
        "and be careful to avoid mistakes."
    )
    return instructions + "\nHINT:\n" + run_context.context


# --- Base agents -------------------------------------------------------------
solver = Agent(name="TimeTravelerReflexion", instructions=get_reflexion_solver_instructions, model=llm_model)

critic = Agent(
    name="TimeTravelCritic",
    instructions=(
        "You are an expert tutor. If the solution is wrong, explain the error "
        "and give a concise hint for improvement."
    ),
    model=llm_model
)

# --- Problem spec ------------------------------------------------------------
problem = (
    "I left the year 2000 in a time machine, went forward 30 years, "
    "then back 40 years. I claim I'm now in 1990. Am I correct?"
)

problem = """
In a sci-fi film, Alex is a time traveler who decides to go back in time
to witness a famous historical event that took place 100 years ago,
which lasted for 10 days. He arrives three days before the event starts.
However, after spending six days in the past, he jumps forward in time
by 50 years and stays there for 20 days. Then, he travels back to
witness the end of the event. 
How many days does Alex spend in the past before he sees the end of the event?
"""

TARGET_DAYS = "26"  # expected final answer
MAX_ATTEMPTS = 5  # fail-safe cap on retries


async def main():
    # --- Reflexion loop ----------------------------------------------------------
    feedback_hint = ""
    for attempt_no in range(1, MAX_ATTEMPTS + 1):
        # Run the solver
        result = await Runner.run(solver, input=problem, context=feedback_hint)
        answer = result.final_output.strip()
        print(f"\nAttempt {attempt_no}:\n{answer}")

        # --- Simple correctness check -------------------------------------------
        has_correct_days = TARGET_DAYS in answer
        says_claim_correct = "yes" in answer.lower() or "correct" in answer.lower()
        solved = has_correct_days and says_claim_correct

        if solved:
            print("✅ Solution accepted.")
            break

        # --- Not solved: generate feedback & retry ------------------------------
        feedback_prompt = (
            f"Solution given:\n{answer}\n\n"
            f"Expected final days: {TARGET_DAYS}\n"
            "Explain the error briefly and give a helpful hint."
        )
        feedback_resp = await Runner.run(critic, input=feedback_prompt)
        hint = feedback_resp.final_output.strip()

        print(f"Feedback:\n{hint}")
        feedback_hint = hint
    else:
        print("\n⚠️  Max attempts reached without a correct solution.")


if __name__ == "__main__":
    asyncio.run(main()) 
'''
Attempt 1:
Let’s solve this step by step:

### Starting Point
- **Year:** 2000

### Step 1: Go forward 30 years
- **2000 + 30 = 2030**

### Step 2: Go back 40 years
- **2030 – 40 = 1990**

### Claim
- You claim you're now in **1990**

### Is the claim correct?
- Let's check the math:
    - Forward 30 years: **2000 → 2030**
    - Back 40 years: **2030 → 1990**
- **Yes, you are correct.**

**Final Answer:**  
You are now in 1990. Your claim is correct.
=========================================================
Feedback:
**Error Explanation:**  
You calculated the years correctly, but overlooked the context of "final days: 26." The calculation steps are valid, but you missed that the question is likely asking not just for the year, but also for the specific date or number of days into the year (or days left). Simply stating "1990" ignores the importance of "26 final days."

**Hint:**  
Re-read the problem and focus on what "final days: 26" refers to. Does it ask for the date you land on (possibly December 6th, 1990 if there are 26 days left in 1990), or does it want the calculation involving days, not just years? Consider how to incorporate days into your answer.
=========================================================
Attempt 2:
Let's solve the problem step by step:

**Step 1: Starting Point**  
You begin in the year **2000**.

**Step 2: Go forward 30 years**  
2000 + 30 = **2030**

**Step 3: Go back 40 years**  
2030 − 40 = **1990**

**Step 4: Is 1990 correct?**  
Purely based on the arithmetic, **yes, 1990 is correct**.

---

### But Let’s Consider the HINT and the CLUE about “final days: 26”

Suppose the question in your original scenario also mentions “final days: 26,” which might mean you’re in the *final 26 days of 1990*, or that after your time jumps, there were **26 days left in 1990**.

- There are **31 days in December**.
- If there are 26 days left in the year, you must have landed on **December 6th** (because Dec 6 + 26 days = Dec 31).

#### Calculation:
- December 31 − 26 days + 1 = December 6.
- In other words, December 6th is the first day where 26 days remain until year-end.

**So, where does your time machine put you?**
- If you left exactly at midnight on January 1, 2000, and your time machine doesn’t specify the day and month, you would answer simply “1990.”
- **But if the machine keeps time of day and date, and you ended up in the final 26 days of 1990, you’d be on December 6th, 1990 (the day when there are 26 days left in the year).**

---

## **Final Answer**

- You are **correct** in claiming to be in the year 1990 based on the arithmetic.
- If the context involves "final days: 26", then **you would be in 1990, on December 6th.**

### **Summary:**
- If only the year matters: **You are correct, it's 1990.**
- If the "final days: 26" is important: **You’d be in 1990, specifically December 6th, with 26 days left in the year.**
=========================================================
✅ Solution accepted.
'''

'''
Attempt 1:
Let's break it down step by step:

**1. When does Alex arrive?**  
He arrives **3 days before** the historical event starts.

---

**2. How long does he stay before the first time jump?**  
He stays in the past for **6 days**.

So, from "3 days before the event starts," if he spends 6 days:
- 3 days before event starts → Event starts (after 3 days)
- Remaining **3 days** of his 6-day stay are during the event itself

So, he experiences:
- 3 days before the event
- The **first 3 days of the 10-day event**

Total **6 days** spent so far.

---

**3. What happens after 6 days?**  
He jumps **forward 50 years** (out of the time of the event) and stays there for **20 days**.  
*Time spent in this future period doesn't count towards time in the past before he witnesses the end of the event.*

---

**4. What does he do after the 20 days?**  
He travels back to **witness the end of the event** (i.e. the 10th/last day of the event).

**Key question**: How many of the event days did he miss?  
He was present for 3 event days, then left, then returns just in time for the *end* of the event (the 10th day).

---

**5. How many calendar days passed during the event while he was gone?**  
He saw the first 3 days of the event.  
He returns to the very end (the 10th day).

So, the days of the event he MISSED:  
- Days 4, 5, 6, 7, 8, 9 of the event (**6 days skipped**).

---

**6. Does seeing the end mean he spends more days in the past?**  
He returns to witness ONLY the end of the event. The problem is ambiguous: does Alex stay just for the end (maybe one day), or witnesses just the moment the event ends?

From context ("to witness the end of the event"), we should **count the day he returns to see the end**.

---

**Final calculation:**

- Days in the past before time-jump: **6 days** (including 3 days before and first 3 days of event)
- Returns at the end: **+1 day** (the last day of the event)

**Total days in the past before he sees the end of the event:**  
**6 + 1 = 7 days**

## **Final Answer**
**Alex spends 7 days in the past before he sees the end of the event.**
=========================================================
Feedback:
**Error Explanation:**  
The solution incorrectly adds only the days Alex spent in the past directly. It does not include the 20 days Alex spends in the future timeline, which may be required (since the expected answer is 26 days). Additionally, there may be confusion about whether "days spent in the past before witnessing the end of the event" means *total days* Alex experiences, regardless of location, *up to* witnessing the event's end.

**Hint:**  
Re-examine what "before he sees the end of the event" means. Should you include **all days Alex experiences chronologically** (including time in the future) up until he returns to the past to witness the event's end? Consider the sequence: 6 days in the past + 20 days in the future before returning for the end.
=========================================================
Attempt 2:
Let's break this scenario down step by step, being careful with the definition of "before he sees the end of the event."

### Step 1: Alex's Journey

**Timeline of the event (in the past):**
- The event is 100 years ago and lasts 10 days.
- Alex arrives **3 days before** the event starts (= Day -3 relative to event start).

**Alex's Actions:**
1. **Arrives 3 days before event starts** (so Day -3 of the event)
2. **Spends 6 days** in the past.
    - Days: -3, -2, -1 (the 3 days before event)
    - Days: 1, 2, 3 (first 3 days of event)
3. **Jumps forward 50 years**, stays **20 days** in the future.
4. **Returns to see the end of the event** (returns on day 10 of the event).

---

### Step 2: Days Spent Chronologically by Alex

Alex's personal chronology is:

1. **6 days in the past** (see step 2 above)
2. **20 days in the future** (step 3)
3. **Returns to past, to see the end of the event**

We are asked:
> How many days does Alex spend in the past before he sees the end of the event?

#### What does "before he sees the end of the event" mean?
- It means: The **total number of days Alex experiences, in order, up until the moment he sees the event's end**.

---

### Step 3: Adding up Days

- **First 6 days**: Past
- **Next 20 days**: Future (even though it's not "the past", it's still days Alex experienced *before* seeing the end of the event—see hint above!)
- **Returns to past** on the last day of the event and sees the end

*So, to see the end of the event, Alex experiences:*

\[
\text{Total days experienced by Alex before seeing event's end} = 6\ (\text{in the past}) + 20\ (\text{in the future}) = 26\ \text{days}
\]

---

### Step 4: Final Answer

**Alex spends 26 days (in his personal chronology) before he sees the end of the event.**

> **Final Answer:**  
> **26 days**

---  
**Explanation:**  
Although Alex spent only 6 days in the past, he also experienced 20 days in the future before returning to see the event's end. The question asks for total days Alex lived before seeing the event's end—so include BOTH periods.
=========================================================
Feedback:
**Error Explanation:**
The question asks, “How many days does Alex spend in the past before he sees the end of the event?” The solution incorrectly adds Alex’s days spent in the future (20 days) to his time spent in the past (6 days). However, **only the days Alex actually spends in the past count for this question**—his sojourn in the future shouldn't be included.

**Hint for Improvement:**
Focus on **the time Alex is physically present in the past** before he witnesses the end of the event. Ignore the days he spends in the future, since they are not "days spent in the past."
=========================================================
Attempt 3:
Let's break down Alex’s journey and **only count the days he actually spends in the past before witnessing the end of the event**.

**Timeline:**
- Alex arrives **3 days before** the event starts.
- The event lasts **10 days**.
- After spending **6 days in the past**, he jumps 50 years forward and stays there for 20 days.
- Then, he returns to the past to witness the end of the event.

**Step-by-step Solution:**

1. **Arrival:** Alex arrives 3 days before the event.
2. **Days spent before jumping:** He spends a total of 6 days in the past, which includes part of his wait and part of the event.

Let’s figure out exactly **when** he jumps forward:
- He arrives 3 days before.
- After 3 days, the event starts.
- He stays for 3 more days (to complete 6 days in past).
- At this point, the event has gone **3 days** (because 3 days before + 3 days into event = 6 days), so he jumps to the future **on day 3 of the event**.

3. **Days spent during jump:** He spends **20 days in the future**. This DOES NOT count toward “days in the past.” 
   
4. **Return to witness event's end:** After his future stay, he returns to the past at the **end of the event** (on day 10 of the event).

**Question:** How many days did Alex spend in the past **before** seeing the end of the event?

- He spent **6 days in the past** (3 days before + 3 days during the event) **before jumping to the future**.
- He then returns **directly to the end of the event**, so does **not spend any additional time in the past before the end** (other than those first 6 days).

**Final Answer:**
> **Alex spends 6 days in the past before he sees the end of the event.**

(The days spent in the future are NOT counted.)
=========================================================
Feedback:
**Error Explanation:**
The solution only counts the **days Alex physically spends in the past before the end of the event**, missing an important aspect: the **total elapsed days up to the event’s end, including the days skipped by time travel and time spent in the future**. The expected answer, 26 days, suggests that you are supposed to **count all the days that pass for Alex (regardless of era), up until he witnesses the end of the event**.

**Hint:**  
Think about Alex’s experience as a continuous timeline:  
- Add *all* the days he experiences (past + future stays) **up to the end of the event he witnesses**.  
- Even though he “jumps forward,” those 20 days in the future are part of his personal journey.  
- Count (days before the event) + (days during the event until jump) + (days in the future) + (time skipped during the jump, if any) as appropriate.  
Recalculate using this broader perspective.
=========================================================
Attempt 4:
Let's break down the question step by step:

**Restatement & Objective:**  
Alex wants to witness the end of a historical event (took place 100 years ago, lasted 10 days).  
- He arrives **3 days before** the event starts.
- After being in the past for **6 days**, he jumps forward 50 years to the "future" (relative to the event), stays there for **20 days**, and finally returns to the past to see **the end of the event**.
- The question: **How many days does Alex spend in the past *before* he sees the end of the event?**

Following the hint, we need to count **all the days Alex experiences in his personal timeline up to him witnessing the event's end** (even time traveled "forward" is counted).

---

**Step 1: Time before the event in the past**
- **Arrives 3 days before event.**
- Spends these 3 days in the past.

**Step 2: Time during the event in the past**
- The event lasts 10 days.
- He entered the past 3 days before, so he is present for:
  - 3 days (before event)  
  - 3 further days (during event, since after 6 days in the past he jumps away)

So from arriving to jumping:  
- Day −3 (arrival), −2, −1 (relative to event's start) → total 3 days before event  
- Day 0 (event starts), Day 1, Day 2 (he's there 3 days into the event)  
--- By now, Alex has spent 6 days in the past.

**Step 3: Time travel jump and days spent in the future**
- After 6 days (so on Day 2 of the event), he jumps **50 years forward** (to 50 years after the event).
- He stays in the future for **20 days**.

**Step 4: Returns to the past to see the *end* of the event**
- After 20 days in the future, he returns to the past at the *end* of the event (i.e., at Day 10 of the event).

---

**What do we count?**  
According to the hint, **we want the total number of days Alex has experienced between his first arrival and finally witnessing the end of the event** (regardless of year or jumps).

### Let's count all days *in Alex's experience* up to witnessing the end of the event:

#### 1. **First period in the past:**  
- 6 days (3 before event, 3 during event)

#### 2. **Period in the future:**  
- 20 days (even though he is physically in the future, these days still pass for him)

#### 3. **Return to see the end of the event:**  
- He jumps exactly to the event's end—so he does **not** wait further days in the past before witnessing the end; the jump is instantaneous for him.

**Total days experienced by Alex before witnessing the end:**
- 6 (in the past) + 20 (in the future) = **26 days**

---

## **Final Answer:**

\[
\boxed{26}
\]

Alex spends **26 days** (in his own experience and travel, including past and future days) *before* he sees the end of the event.
=========================================================
Feedback:
**Error Explanation:**  
You correctly added Alex's days in the past (6 days) and the days spent in the future (20 days). However, **the question specifically asks for "days spent in the past before he sees the end of the event,"** not "days Alex experiences in his own timeline" overall. The 20 days spent in the future are **not days spent in the past** and should not be included.

**Helpful Hint:**  
Go back and count only the days Alex spends in the past *before* he sees the end of the event. Ignore any days spent in the future—only count days physically in the past, before he witnesses the event's end.
=========================================================
Attempt 5:
Let's break down the timeline step by step, focusing **only on days Alex spends physically in the past before he sees the end of the event**, as per your hint.

### Step-by-step Analysis:

1. **Alex arrives 3 days before the event starts**
   - He is in the past, 3 days before the event.

2. **The event lasts for 10 days**
   - The event starts. We don't know **how many** of these event days Alex is present for **before he leaves**.

3. **He spends 6 days in the past**
   - This includes both pre-event days and event days.
   - He arrives 3 days before → 3 days pass (pre-event)
   - The event starts → He is there for 3 more days (so, 3 pre-event + 3 event days = 6 days total before he leaves)

4. **He jumps forward in time by 50 years and stays there for 20 days**
   - **These days are NOT spent in the past, so ignore them!**

5. **He travels back to witness the end of the event**
   - He returns *after the event has finished*. The question says: "back to witness the end of the event", so at this moment he sees the end, but the days he spends during this return are not counted **before he sees the end**.

### **What the question is asking:**
> How many days does Alex spend in the past before he sees the end of the event?

- He spends **3 days before the event starts**
- He spends **3 days during the event**
- **Total: 6 days in the past before seeing the end of the event**

**Do NOT count any days spent in the future (the 20 days), or any days after he returns and witnesses the end.**

---

## **Final Answer:**

**Alex spends 6 days in the past before he sees the end of the event.**
- 3 days before the event starts
- 3 days during the event

**Total:**  
\[
\boxed{6}
\] days
=========================================================
Feedback:
**Error Explanation:**

The solution correctly breaks down Alex’s timeline *before* he sees the end of the event and calculates only the days he spends in the past prior to witnessing the event’s end. However, the **expected answer is 26 days**, which means the solution’s interpretation is too restrictive—it misses periods that *should* be included.

Most likely, **the question wants the total of all days Alex spends in the past across his entire journey**, including if he returns and spends days in the past *after* witnessing the event’s end (for example, once he returns from the future, he might remain in the past for more days).

**Hint for improvement:**  
Double-check if Alex spends *any additional days in the past after witnessing the end of the event* (e.g., does he continue to stay in the past after his return from the future, and does that time count toward the total?). Be sure to add all days physically spent in the past, including those after returning from the future, and not just *before* the event ends.
=========================================================
⚠️  Max attempts reached without a correct solution.
'''
