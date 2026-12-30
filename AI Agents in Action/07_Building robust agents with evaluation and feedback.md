* Evaluation and feedback provide the discipline that makes agent robustness measurable and improvable.
  * They do not produce robustness on their own; a poorly architected agent will fail in ways that no evaluation suite can fix.
  * What evaluation and feedback give you is visibility into how the system actually behaves and a mechanism for iterating toward better behavior over time.

* Agent evaluation takes many forms, from benchmark and red team testing to grounding checks and agents that evaluate other agents.
  * Feedback systems developed for agents come from human reviewers, evaluator agents, test outputs, and self-assessment.

## Introducing agent evaluation and feedback

* Agents rely on an internal evaluation and feedback mechanism that is activated in the Learn step of the senseplan-act-learn process loop.
  * In addition, we can provide external mechanisms that evaluate and provide feedback to the agent or to ourselves.

* Figure 7.1 highlights the various steps and systems that may be used for agent evaluation and feedback: red team and benchmark testing, ground or critic agent evaluators, and human evaluation

<img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/f7018570-4e75-4515-b4b5-70cfe1db3d99" />

* Each evaluation type can provide feedback through one of two paths.
  * It may flow directly back to the agent through critic agents, grounding checks, or other in-loop evaluators that influence the agent’s next action.
  * Or it may flow into an evaluation database that stores test results and human feedback for later analysis, regression detection, and training signal.

* Evaluation itself takes 3 main forms, each suited to different kinds of correctness.
  * [Deterministic test cases] handle structured outputs where correctness can be checked exactly (the agent returned the expected schema, called the right tool, produced output that matches a known good answer).
  * [LLM and agent evaluators] handle fuzzier natural-language judgments, where correctness is a matter of degree rather than a match (rubric scoring, classification, or comparing two outputs for relative quality).
  * [Human evaluators] handle the cases the other two miss: edge cases, policy concerns, tone problems, and anything that requires real-world judgment.
 
* From this database, we can attach a specialized feedback agent whose role is to constantly review evaluations and feedback.
  * This agent can generate reports and dashboards or send alerts if some activity becomes critical.
  * While not all systems require all forms of evaluation and feedback, you generally want to employ the following methods when appropriate:
    * [Red team testing]—This evaluates whether specific terms, phrases, or patterns will break your system.
      * Any user-facing agent or agent system should undergo some form of red team testing.
    * [Benchmark testing]—Tests how well an agent solves or attains a known problem or goal.
      * These comprehensive tests are intended to cover entire agent systems but can also be used to evaluate individual agents.
  * [Human feedback]—Any user-facing agent system should provide a way for users to give feedback through thumbs up/down ratings, comments, or both.
    * [Human feedback] is the foundation for how real agent systems are evaluated and improved in production, not a supplementary input.
    * Raw feedback is noisy, though, and needs to be handled before it can drive decisions.
    * Statistical aggregation, outlier detection for coordinated or anomalous patterns, stratified sampling that weights expert versus casual users, and follow-up review on flagged outputs are the practical techniques for separating signal from noise.
  * [Grounding agent]—This agent applies grounding evaluation to RAG systems, checking whether a response is grounded in the context the knowledge agent retrieved.
    * Grounding itself is a general technique for verifying that model output ties back to a verifiable source, and it applies beyond RAG to tool-call validation, memory verification, and citation auditing.
    * The grounding agent is the implementation; grounding is the technique.
    * Take the source, take the output, and check whether the output’s claims are supported by the source.
    * Apply it wherever the agent has an authoritative source to defer to.
  * [Evaluation/critic agent]—This agent provides an additional level of evaluation and feedback for internal reasoning during planning, determining goal completion, and understanding action output.
    * Although this type of agent can be added to any agent workflow, it is commonly used in the flow and collaboration multiagent patterns.

* You may encounter other evaluation and feedback patterns that derive from or extend these methods.
  * Do not wait until the later stages of development to employ evaluation and feedback.
  * Much as testing drives test-driven development (TDD), the same practices apply when building agents.
 
## Implementing test-driven agent development (TDD)
* Test-driven development is an established software engineering practice where tests are written to express requirements before the implementation that satisfies them.

* Defining what a good agent response looks like and then building the agent to satisfy that definition is more disciplined than building the agent and hoping the evaluation catches problems later.

* As shown in figure 7.2, this approach is known as [test-driven agent development (TDAD)].

* The agent version of “what good looks like” is usually expressed as rubrics rather than unit tests.
  * [Rubrics] specify the criteria a response should meet (factual accuracy, grounding in retrieved context, appropriate tone, structural correctness), and the evaluation pipeline checks the agent’s output against those criteria.

  <img width="500" height="450" alt="image" src="https://github.com/user-attachments/assets/34abec81-2bb8-463b-8101-576ce680691e" />

* Examples of incorrect outputs and incorrect intermediate behavior help evaluation agents distinguish good runs from bad ones.
  * The same agent that produced a correct answer through five wrong tool calls is not the same as one that produced it through two right ones, and a complete test will catch the difference.
 
* Then we test, and at the start of testing we should expect the agent to fail.
  * Because the LLMs that power agents are variable, run each test multiple times to confirm the failure is consistent rather than a one-off sample.
  * From the failure, identify the minimum updates to the agent’s prompt and tools that will let the benchmark pass
  * Try the smaller changes first and only escalate when they do not fix the failure, like change single word.
  * Bloated prompts emerge from teams that add a paragraph every time something goes wrong, never delete anything, and end up with multipage system prompts where each section contradicts another.
 
* For example, one benchmark may force an agent to think step by step, while another may require it to answer quickly without thinking.
* In such cases, when benchmarks start to break down, you may want to consider the following questions and options:
  * Should all benchmarks pass?
    * If the answer is no, use the failing benchmarks as an example of wrong output.
    * Another reason the answer may be no is that you expect the agent to perform well on only 90% of your established tests.
    * This may be because you have dozens or hundreds of benchmarks developed over time, and achieving a 100% pass rate is not always practical.
  * Does adding an agent make sense?
    * If your agent is passing most benchmarks but failing on a subset, one option is to add a specialized agent that handles only those cases.
    * This introduces a routing problem (which agent answers a given input), and the router itself can make mistakes that increase the overall error rate before specialization pays off.
    * Routing accuracy is its own evaluation problem.
  * Should you refactor your entire agent?
    * Adding agents is a lot more work, and often it makes more sense to break the agent down and rebuild it.
    * Fortunately, rebuilding an agent often only involves recreating the agent’s instruction prompt from the beginning.
    * This time, when you rebuild the agent, the instructions focus on the benchmarks that caused the most problems or are the most complex.

### Exploring TDAD in practice
* Figure 7.3 presents a single-agent system and some initial benchmarks we would expect this agent to achieve.
  * In this example, our benchmarks consist of a set of questions specific to some fictional source material.

* In the figure, the RAG agent relies on a simple retrieval architecture pattern.
  * In this pattern, an agent receives a question about some external knowledge it has access to.
  * From there, it breaks the question down into searchable words and phrases and then uses those terms to search its knowledge base.
  * If knowledge is found, it uses that as context to answer the user’s question; otherwise, it says that nothing was found.
  * This answer is then passed to an evaluator along with the expected and incorrect answer candidates paired with the benchmark.
  * The evaluator then uses this information to determine whether the benchmark passed or failed.
  
  <img width="600" height="450" alt="image" src="https://github.com/user-attachments/assets/e8d333de-5961-4ad9-b86f-d6150b98aadb" />

* Listing 7.1, our goal with TDAD is to build the minimal set of instructions with the minimum set of tools to pass all our benchmark goals.

  <img width="250" height="450" alt="image" src="https://github.com/user-attachments/assets/d84e7aa4-0344-40cc-848d-618554538a38" />

* 01_RAG_agent.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/07_code/01_RAG_agent.py) - as expected, the agent will fail every test
    
### Refactoring the agent

  <img width="400" height="150" alt="image" src="https://github.com/user-attachments/assets/833252e8-ddda-48e7-abd0-e773a71ea5d4" />

#### Agent prompt design rule
* Modern practice registers tool metadata (names, descriptions, parameter schemas) through the SDK, and the model uses that metadata to choose tools without the prompt walking through each one.
  * The shift is that prompts no longer need to repeat what the tool metadata already says.

* Tool instructions have not disappeared, though.
  * AGENT.md files, system-prompt sections, and inline guidance are still common when specific tools need specific handling (use this tool only for legal queries, and prefer the local tool over the remote one).
  * The shift is in responsibility, not requirement.
  * Output format follows the same pattern.
  * Structured output libraries let you declare the response shape (a Pydantic model, a JSON schema), and the SDK expands that declaration into the prompt and enforces validation.

* Formatting and tool-use instructions should be provided outside the prompt.
  * For formatting, this means setting the output type on the agent and then constructing the output you want from that strongly typed format.
  * For tools, the tool description and the comment at the head of the function should provide the explanation the agent requires to use the tool.

* Keeping formatting and tool details out of the instruction prompt makes it easier for the agent to adapt to new tools or output formats without rewriting prose.
  * Long, specific system prompts are common in production, especially for agents that need to avoid certain behaviors, enforce policies, or operate in regulated domains; the system prompts shipped by major LLM
providers themselves often run several thousand tokens.

* Any time you change an agent’s instructions, the agent may behave differently.
  * The risk varies with what you change: tightening a constraint usually has predictable effects, while adding a new section or modifying tone can interact with the rest of the prompt in ways that surface only under evaluation.
  * The right move is not to avoid prompt changes but to evaluate the impact of each change against your benchmarks before treating the new prompt as the new baseline.

* Run the refactored agent against the benchmark, and you will see roughly 40% accuracy, with two of five questions answered correctly.

* The trace output in listing 7.3 shows where the failures come from.
  * The agent sends its first query directly to the retrieval tool, and when the retrieval returns weak or empty results, the agent accepts the absence as the answer rather than trying a different query.
  * The diagnostic is worth seeing clearly because it tells us exactly what to fix.
  * The fix lives in the agent’s instructions, not in the retrieval system.

  <img width="400" height="300" alt="image" src="https://github.com/user-attachments/assets/37411659-6d4d-4b0b-9ee5-aa139b28f74f" />

* We can modify the tool instructions to tell the agent to use only simple queries (1 to 2 words), or we can modify the instruction prompt.
  * As mentioned earlier, our preference should always be to correct the tool-use description if an agent is struggling to use a tool.

* 02_RAG_agent.py- [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/07_code/02_RAG_agent.py) - Couple of found, not matched
  
* Listing 7.4 shows an updated function/tool to clarify that the tool is best used for keyword searches. So we also renamed the tool to make that clearer to the agent.

  <img width="450" height="250" alt="image" src="https://github.com/user-attachments/assets/cb08091c-00cb-4580-bb79-5de9a2d2108c" />

* Run the code and you will see roughly 60% accuracy on the benchmark, with three of five questions counted as correct.
  * Two of the failures in this run are not retrieval problems at all: the agent returns “Photons.” instead of “photons” and “Water currents” instead of “currents,” both of which are correct answers that fail the evaluator’s strict equality check.
  * This is a useful failure to encounter because it surfaces one of the most common evaluation bugs in agent development.
  * Strict equality (expected == actual) on NL output is almost always too brittle.
  * Tightening or loosening punctuation, case, and trailing words is normal model behavior, and an evaluator that does not normalize for these will flag correct answers as wrong

* The fix lives in the evaluator, not in the agent. Changing the check to something like expected.lower() = actual.lower() accepts the agent’s outputs as correct and returns the benchmark to 5/5.
  * For production benchmarks, normalization (lowercasing, stripping trailing punctuation, removing whitespace) is the minimum; LLM-as-judge evaluators handle the harder cases where multiple phrasings can be correct.
  * If your score is 100% after the evaluator fix, rerun the test to confirm consistency before concluding the agent is solid.

* 03_RAG_agent.py - [Code ](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/07_code/03_RAG_agent.py) - All Matched.

### Extending evaluation with an agent evaluator
* To handle more complex output, we will use an agent to evaluate and score the benchmark.
  * Listing 7.5 shows the addition of an agent evaluator that outputs a strongly typed pass/fail result and includes instructions for performing the evaluation.

  <img width="81450" height="350" alt="image" src="https://github.com/user-attachments/assets/9567a186-cf65-4a48-91a9-f1eed29a9018" />

* Next, Code changes to our agent evaluation loop by adding the agent evaluator, as shown in listing 7.6.
  * This dictionary, converted to a string, is used as input to the evaluation agent to guide its response.
  * Using a dictionary instead of, say, JSON provides cleaner, more structured input for the LLM.

  <img width="450" height="350" alt="image" src="https://github.com/user-attachments/assets/3ef87f35-1bbb-4c4c-82bd-64b9e69b7296" />

* 04_RAG_agent.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/07_code/04_RAG_agent.py) - 3 matched

## Employing grounding, critic, and evaluation agents
* Figure 7.4 compares the three patterns - [grounding agents, critic agents, and evaluation agents], use to evaluate an agent’s output for a specific application or use case, such as knowledge RAG.

  <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/edddb0b4-9a49-4be9-b47a-a9440da4310c" />

* [The grounding agent] is specific to the RAG or retrieval agent and is used to make sure the output is grounded in the context the agent used to create the answer.
  * A grounding agent may provide feedback and force the retrieval agent to regenerate the answer or block it entirely.
  * This agent is essential when the answer needs to be grounded in the context of the source material.

* [Critics] evaluate generated content and provide feedback when it does not meet the criteria or rubric.
  * They block content that fails evaluation and require regeneration, with a retry ceiling to prevent infinite loops.

* The retry ceiling is a real architectural decision, not a casual heuristic.
  * What happens on the fourth attempt determines whether the system fails safely or becomes a hidden source of bad output.
  * Common patterns include returning a static fallback response with an apology, escalating to a human reviewer for outputs above a certain stakes threshold, returning the best of the failed attempts with a confidence flag, or surfacing an explicit “could not produce acceptable output” error to the calling system.

* The right choice depends on context.
  * User-facing systems usually need graceful fallbacks (a generic but safe response is better than an error).
  * Internal pipelines can fail loudly because the downstream system needs to know retries were exhausted.
  * Highstakes work earns human escalation because returning anything automatically when the agent has failed three times in a row is the wrong move.

* For more complex output that may combine retrieval and novel generation, we use rubrics to help align the content by providing evaluation as feedback during generation.
  * Because determining the cause of failures in this process may be expensive, the feedback/evaluation is sometimes combined with the complex output.
  * This allows users to understand and evaluate the output themselves and adjust accordingly
 
### Reviewing the grounding agent
* As a review, grounding is the process of making sure an answer is supported by context and citations.
  * The practice of grounding isn’t limited to RAG knowledge agents; the concept can also be applied to other patterns, such as agent critics.
  * Figure 7.5 revisits the architecture of the RAG knowledge agent, now with a grounding guardrail agent.
  * Adding a grounding agent requires the retrieved knowledge context to be passed to both the RAG agent and the guardrail agent.
  * The RAG agent uses the context to generate an answer, and the grounding agent confirms that the answer is grounded in the context.

* After the answer routes through the grounding agent, a few options are possible.
  * You can send the answer back to the agent with feedback for approval or rejection, essentially acting as a critic; approve or block the answer and output a static answer; or pass the grounding results on as part of the final answer.
  * Your Choice, For example, you might have a grounding agent reject an answer three times before blocking the output entirely and providing a static statement.

  <img width="450" height="350" alt="image" src="https://github.com/user-attachments/assets/238174b5-bdb8-4ca5-9f7e-1366c677dfb8" />

### Grounding the RAG agent
* Listing 7.7, the grounding agent will use to provide feedback on how well an answer is grounded.
  * a new tool lets the agent retrieve the last context used to answer a question.
  * When building a grounding agent, it is best to keep it generic so that it can be reused for other knowledge agents.

  <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/271bf98c-7527-4262-94c8-1c57a6e8e8aa" />

* Updated benchmark loop, We won’t worry about the agent evaluator in this example, but we could use TDAD to help refine and improve the grounding agent.

  <img width="400" height="200" alt="image" src="https://github.com/user-attachments/assets/75e9e0dd-5765-4112-a7ec-eb8000a5e2a8" />

* For this simple example, the grounding output is combined with the final output to help us gauge the effectiveness of the grounding.
  * see how well the grounding agent ensures that the agent relies only on the provided context to answer the question.
  * Examine the output for each benchmark question to confirm how well the grounding agent is working.
 
* 05_RAG_grounding_agent.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/07_code/05_RAG_grounding_agent.py) - 1st 3/5, 2nd time 5/5 answered

### Implementing grounding agents as guardrails
* Generally, when employing a grounding agent, you want ungrounded output to be blocked.
  * You then either have the answer-generating agent regenerate or block the answer with a static response.
  * With the OpenAI Agents SDK, we can easily add a grounding agent to act as a guardrail and enforce both patterns.

* Listing 7.9 shows the code for the output grounding guardrail and updated RAG agent.
  * In this code, the agent is now embedded in the guardrail function.
  * If the  grounding fails, the tripwire-triggered property of the output is set to true, allowing an exception to be thrown.

 <img width="400" height="350" alt="image" src="https://github.com/user-attachments/assets/9cb17420-b79e-403e-ba91-cf58cd20d676" />

* listing 7.10 shows a main function that runs the agent and watches for tripped guardrail exceptions.
  * We call the RAG agent to answer the question within a try/except block.
  * Because the agent has an output guardrail, we check for triggered exceptions, which indicate that the guardrail failed.
  * In this case, the guardrail is triggered if the answer is not grounded in the context.

  <img width="400" height="300" alt="image" src="https://github.com/user-attachments/assets/4bd75eba-ff1a-4619-a93e-86d8993f6664" />

* When the guardrail is triggered, we output a static response.
  * But we could  have the RAG agent try again and provide feedback captured in the trigger from the grounding agent.
  * Either way, we now have a RAG agent whose answers are constantly evaluated to ensure that they are grounded in the knowledge context the agent has access to.
  * This can be critical if you need to be 100% sure that you are not providing invalid, incorrect, or potentially dangerous answers.

* 06_RAG_grounding_with_guardrails.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/07_code/06_RAG_grounding_with_guardrails.py) - 3 passed, 1 failed, 1 answer_is_grounded false.

### Understanding the role of rubrics in evaluation
* The evaluation strategy depends on what the agent is producing.
  * Agents that produce structured outputs against a known target (classification labels, extracted fields, optimization decisions) can be evaluated using traditional metrics such as accuracy, precision, recall, and F1 score.
  * The right-or-wrong question has a clean answer in these cases, and the standard ML evaluation toolkit applies directly.

* Agents that produce open-ended natural-language outputs (summaries, explanations, plans, creative content) require different methods.
  * Accuracy is rarely well defined when multiple phrasings can be correct and quality is multidimensional, which is why rubrics,
  * LLM-as-judge evaluators, and human review take over from numerical metrics.
  * Most production agents are a mix of both kinds, with structured pieces evaluated numerically and natural-language pieces evaluated through rubrics or by judges.

* Picking the right evaluation method for each piece of the agent’s output is part of the design work.
  * Defaulting to rubrics when accuracy would suffice creates unnecessary evaluation complexity, and defaulting to accuracy when rubrics are needed yields brittle measures that miss what actually matters.

* In education, a rubric defines structured criteria and standards a student must meet to receive a particular grade.
  * The same idea applies to evaluating agent output, with one important addition: the rubric itself has to be validated against human judgment, or it scores consistently but consistently wrong.
  * We can follow these steps to define a rubric to evaluate the output’s performance:
    * 1.[Identify the purpose and objectives].
      * Determine the goals you want the output to accomplish.
      * For example, do you want to evaluate the quality of recommendations for a given audience or the overall quality for a given subject, format, or other input?
    * 2.[Define criteria].
      * Develop a set of criteria or dimensions that you will use to evaluate the output.
      * These criteria should align with your objectives and provide clear guidelines for assessment.
      * Each criterion should be specific and measurable.
      * For example, you may want to measure a recommendation by how well it fits the genre, subject, and format.
    * 3.[Create a scale].
      * Establish a rating scale that describes the levels of performance for each criterion.
      * Standard scales include numerical scales (e.g., 1–5) or descriptive scales (e.g., Excellent, Good, Fair, Poor).
    * 4.[Provide descriptions].
        * For each level on the scale, provide clear and concise descriptions that indicate what constitutes a strong performance and what represents a weaker performance for each criterion.
    * 5.[Apply the rubric].
      * When assessing a prompt or agent persona, use the rubric to evaluate the prompt’s performance against the established criteria.
      * Assign scores or ratings for each criterion, based on the descriptions for each level.
   * 6.[Calculate the total score].
     * Depending on your rubric, you may calculate a total score by summing up the scores for each criterion or using a weighted average if some criteria are more important than others.
   * 7.[Ensure evaluation consistency].
     * If multiple evaluators are assessing the profile, ensure consistency in grading.
   * 8.[Review, revise, and iterate].
     * Periodically review and revise the rubric to ensure it aligns with your assessment goals and objectives.
     * Adjust it as needed to improve its effectiveness.

* [Rubric evaluation] is a concept that can be applied in a critique or evaluation of output.
  * It defines how well a response aligns with a given rubric’s specific criteria and standards.
  * You can also think of this as the baseline expectation for an output.
  * There are several other important considerations when using grounding with profile evaluation.
* The list below highlights some key considerations for each concept we have covered:
  * [Rubrics]—Rubric development and evaluation involve aligning responses with the criteria, objectives, and context defined by the rubric and output.
    * This is a complicated process that may require additional iteration to refine the best rubric for your specific use case.
  * [Evaluation]—Evaluating involves assessing whether a response directly addresses the rubric criteria, stays on topic, and adheres to any provided instructions.
    * There are many ways to evaluate LLMs, from having them act as a judge or evaluator to using deterministic code or a human.
  * [Scoring]—Evaluators and evaluations gauge accuracy, relevance, and adherence to standards when assessing rubrics.
    * When building rubric evaluation systems, be sure to record and track scores for later analysis and improvement.
  * [Logging]—Logging captures every input, output, and intermediate step produced by the agent and its evaluators, creating a trail that can be reviewed, queried, and replayed later.
    * Without logs, agent failures show up as user complaints with no way to reconstruct what happened.
    * With logs, the same failure becomes a debuggable trace.
    * Logging needs to cover the evaluator agents too, not just the agents producing the final response.
    * An evaluator that incorrectly passes bad output or fails good output is a silent source of error that only logs can surface.

* A well-evaluated response aligns with all the rubric criteria within the given context and objectives.
  * Responses that fail miss the criteria, context, and goals entirely.
 
### Building a rubric critic agent
* As the concept of rubrics may still be abstract, let’s look at how to apply them to an image generation example.
  * In this example, we want to make sure our image style guidelines are used when generating an image.
  * Listing 7.11 shows the base image generation agent, which we later enhance by adding a critic agent.

* This code creates an agent that uses the Agents SDK ImageGenerationTool to create an image with a specified set of style guidelines.
  * The agent runs with an image description and internally uses the image tool to generate the image.
  * To get the image, we loop over the items in the response, look for tool calls, and extract the image output from the tool call.
 
    <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/076fc8da-bb8d-4f56-92bc-40ffbe2dd8bc" />

* A critic agent is a specialized evaluator that scores output against the entire rubric (criteria plus scale).
  * We can build on this example by building a critic agent that evaluates the image according to the style guidelines rubric.
  * The critic agent rates how  well it applies the styles.
  * It then passes or fails the image based on these guidelines and the accepted rubric score.

* 07_image_generation_agent.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/07_code/07_image_generation_agent.py) / [SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/07_code/07_image_generation_agent_sd.md)

### Why rubrics matter
* A pass/fail evaluation from an LLM judge gives very little insight into why an output passed or failed.
 * The criteria in a rubric provide a detailed critique of what was good or bad, which is what lets us refine the bad while preserving the good.
	* The choice of criteria determines what the rubric can see.
	* Useful criteria for agent output go beyond surface quality and into behavior: hallucination rate (are claims supported by sources), reasoning quality (do intermediate steps follow logically), tool usage correctness (right tool, right parameters, right interpretation), and error handling (does the agent recover from failures or compound them).
	* These behavioral criteria pair with the surface criteria from earlier (accuracy, grounding, structural correctness, tone, completeness).
	* The rubric is only as good as the criteria you include.

* let’s go through the process of building a rubric again to evaluate a response output, 8 steps to defining a rubric as applied to our image generation example:
 * [1.Identify the purpose and objectives.] The purpose of our image-generating agent is to generate an image according to a strict set of guidelines.
	* [2.Define criteria.] For simplicity, we will evaluate how a particular output image aligns with the following style guidelines and used previously to generate images:
				```
				## Style Guidelines for All Images:
					- **Consistency**: Each image should maintain the same photographic quality with 3D-rendered elements seamlessly integrated
				- **Color Palette**: Use a consistent scheme of blues, pu ....
				see the above code
				```
 * [3.Create a scale.] Again, keeping things simple, we will use a simple scale of 1–5 (1 is poor and 5 is excellent).
 * [4.Provide descriptions.] See the general descriptions for the rating scale shown next: Score the image on a scale of 1 to 5 using the following scale:
    * 1.**Poor**: The image does not meet the style guidelines at all.
    * 2.**Fair**: The image meets some of the style guidelines but has significant issues.
    * 3.**Good**: The image meets most of the style guidelines but has minor issues.
    * 4.**Very Good**: The image meets all the style guidelines with only a few minor issues.
    * 5.**Excellent**: The image meets all the style guidelines perfectly. Pass the image if it scores 2 or higher, otherwise fail it.
  * [5.Apply the rubric.] At this stage, with the rubric assigned, it is an excellent exercise to evaluate generated images against the rubric manually.
  * [6.Calculate the total score.] For our rubric, we will take an overall score across all criteria. You could also score each element and use a combined or average score for evaluation.
  * [7.Ensure evaluation consistency.] Asking the LLM to grade and then pass/fail provides more consistent results than just asking for a pass/fail.
  * [8.Review, revise, and iterate.] We will review, compare, and iterate on our profiles, rubrics, and the evaluations themselves.

* This basic rubric can now be applied to evaluate the responses for our image generator.
 * We will create a critic agent that follows the rubric and grades the images.
 * It will then pass or fail each image based on the criterion score, which is 2 out of 5 according to step 4 above.

* Listing 7.12 adds the critic agent along with a vision tool (describe_image) and the means to evaluate the styles using our generated rubric.
 * This agent and the image generation agent now run in a loop.
 * The loop is controlled by whether the critic passes or fails the generated image’s style.
 * The loop continues as long as the critic fails the output image.

  <img width="350" height="450" alt="image" src="https://github.com/user-attachments/assets/6e31a3cb-f773-4ac6-824a-6b3fb1867c41" />

 * According to our rubric defined previously, we require a score of 2 out of 5 or higher to pass.
  * This is a low bar set deliberately for the demonstration: the critic passes most images easily and the loop runs to completion in reasonable time.
  * Raising the threshold to 3 or 4 would cause the critic to fail most images and the loop could run indefinitely or hit its retry ceiling.

* In production, this threshold is a critical design decision with real consequences.
 * A threshold set too low ships output to users that fails quality standards.
 * A threshold set too high causes most outputs to fail evaluation, which either burns retry budgets, escalates everything to humans, or starves the system of acceptable responses.
 * The right threshold depends on the cost of a false positive (passing bad output) versus a false negative (failing acceptable output) for the specific application.

* Calibrating the threshold is part of the rubric validation work covered earlier.
 * Score a sample of outputs against the rubric, have humans label which ones should have passed and which should have failed, and set the threshold at the score where the agreement between rubric scores and human judgment is highest.
 * Revalidate the threshold whenever the rubric, the agent, or the underlying model changes.

* The same principles we used to build the critic agent here can be applied to other use cases where the output is generated and varies widely.
 * Even with that variation, we can establish rubrics that allow critical agents to evaluate complex outputs such as images, reports, graphs, and other complicated examples.

##  Phoenix for evaluation and feedback
* The default OpenAI Dashboard Traces page can be beneficial, but as your agent development and systems mature, you need more functionality.
 * [Arize Phoenix] is an excellent open source, it tracks token usage and costs, tool usage, latency, user sessions, metrics, and, of course, agents.
 * It can also be invaluable for diagnosing complex bugs within an agent process.
 * Without trace-level observability, it’s almost impossible to debug or improve complex agent flows at scale.

* On top of all that, it provides mechanisms to track and evaluate agent prompts, models, and other factors.
 * It also offers quick connectivity for most agent platforms, including the OpenAI Agents SDK.
 * Figure 7.6 provides an overview of Arize Phoenix, showing the tracing, tracking, and evaluations it can perform.

* Phoenix provides the ability to trace and track usage across all your agents, as well as capture and record agent activity.
 * After capturing activity, you can quickly and easily create experiments and evaluators based on metadata and annotations or customize them to your use case.
 * If you are a serious agent engineer, it is highly recommended that you include Phoenix in your set of tracing, evaluation, and development tools.

 <img width="450" height="400" alt="image" src="https://github.com/user-attachments/assets/0ee3c391-1d84-412b-a600-9e376b290052" />

###  Connecting to Phoenix
* Phoenix uses the underlying OpenTelemetry tracing mechanism that OpenAI Agents and other agent platforms use by default.
 * In most cases, encounter documentation challenges or package conflicts, but fortunately, GPT-5 or other top-tier models can help resolve these problems.

 ```
 #docker run -it --rm -p 6006:6006 -p 4317:4317 arizephoenix/phoenix:latest
 ```

* Listing 7.13 provides the basic code to connect to Phoenix and start tracing.
 * In this code, we first clear the default OpenAI trace processors by setting set_trace_processors to an empty list.
 * Then we add the Phoenix trace provider and trace the agent with the agent’s trace function.
 * We also set the name of the agent or agent workflow we want to track.

 <img width="450" height="400" alt="image" src="https://github.com/user-attachments/assets/5c7048be-279e-4203-9fa6-384be0120fe1" />

* You can have one or more agents within the trace function, which lets you track agents and agent workflows.
 * run Phoenix as a local Docker container, listing 7.13 browser to http://localhost:6006 and click the Agents project.
 * You should see the dashboard view shown in figure 7.7 , refresh your browser, and it should appear.

 <img width="550" height="350" alt="image" src="https://github.com/user-attachments/assets/89e6fef5-a0b0-4af9-b913-7989b18aedfb" />

* From the Projects page, you can select View Traces, Sessions, Metrics, and Config.
 * On the Traces page, you can drill into the agent workflow, agent, and LLM responses to view latency, token usage, and the raw responses sent to the LLM.

 <img width="950" height="500" alt="image" src="https://github.com/user-attachments/assets/b00fdeb4-bb6a-4ccf-afa9-c68a6f7d47ce" />
 <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/8391206c-8943-462f-9114-a1443dc0e6a5" />

* 09_arize_phoenix_tracing.md - [Code/SD](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/07_code/09_arize_phoenix_tracing.md)

### Adding metadata and session tracking
* Listing 7.14 shows how to add metadata and session tracking to an agent or agent workflow.
 * Here, we add metadata to the agent and LLM traces and track a session.
 * We add using_session and using_metadata in a with block so they attach to all internal traces.
 * Make sure to keep the agent trace block inside any other tracing.

 <img width="500" height="350" alt="image" src="https://github.com/user-attachments/assets/01594012-fe19-42ba-a739-560cdebaebd5" />

* figure 7.8, to see the Metadata column, open the Columns selector in the top right, select the Metadata column, and turn other columns on or off.
 * When the Metadata column is visible, you can click it to expand a selector that lets you quickly filter the traces.
 * Selecting the Metadata column opens a selector that lets you filter on any of the fields by value or expression.
 * This can be a powerful feature for evaluating specific agent activity.
 * Still, it does require you to configure the metadata appropriate to your agent’s use case.

  <img width="450" height="450" alt="image" src="https://github.com/user-attachments/assets/886092dd-5864-4112-816f-1c26202b8cef" />
  <img width="250" height="450" alt="image" src="https://github.com/user-attachments/assets/06a7e88f-1e91-42e4-a419-240f6aa20f56" />

* 10_arize_phoenix_metadata.py - [Code](https://github.com/mkader/AI-Agents/blob/main/AI%20Agents%20in%20Action/07_code/10_arize_phoenix_metadata.py)

### Experimenting with evaluators
* Experimentation and evaluation are powerful features of Phoenix and can be quickly set up and run from the dashboard.
 * This is essentially the “outer loop” of TDAD, where we turn real traces into datasets, run evaluators on them, and feed the results back into prompts, tools, and policies.
 * Before evaluating, we need to create a dataset of spans (LLM responses). Figure 7.9 walks you through selecting and adding spans to a dataset.
 * Run 2 time the above code

 <img width="750" height="450" alt="image" src="https://github.com/user-attachments/assets/43d33bfe-697d-4f70-8049-2333ddf54049" />

* After adding spans to a dataset by selecting them and then clicking Add to Dataset, you’ll be prompted to create a new dataset.
 * Use the default name, and click Create Dataset.
 * After the dataset is created, a green pop-up will appear in the lower-right corner.
 * Click View Dataset, and you’ll see a page like the one shown in figure 7.10.

 <img width="650" height="450" alt="image" src="https://github.com/user-attachments/assets/a9144111-972f-4464-abd9-bc6892d4c8c0" />

 * Click "+ Experiment" -> Run Via SDK -> Copy python code to execute
  * The code provides a simple example of a basic task and evaluator you can run on all the spans in your dataset.
  * Generally, you will want to evaluate LLM responses, but you could also use tool calls, handoffs, and other custom spans you add.

   <img width="750" height="350" alt="image" src="https://github.com/user-attachments/assets/3f4765d2-db4a-49fe-8912-d96eec3efd70" />
   <img width="400" height="450" alt="image" src="https://github.com/user-attachments/assets/6bc981bd-3501-44de-a397-4908f2cf19ad" />

* Evaluator created, ran 2 times 

 <img width="800" height="200" alt="image" src="https://github.com/user-attachments/assets/2416a622-bdca-48d0-8904-be83f42205d3" />
 <img width="700" height="350" alt="image" src="https://github.com/user-attachments/assets/0ab7c788-4712-4081-92d5-9464ca3442b7" />

### Providing feedback with annotations
* Phoenix also provides a powerful mechanism for tracking feedback using annotations.
 * This feedback can be added later through code or tracked directly through the Phoenix dashboard.
 * Before using this feature, though, we must create a set of annotations, as shown in figure 7.11.

* After we create the annotation, we can use it by returning to the Traces page and selecting a span we want to mark with the annotation.
 * In most cases, you will again want to attach annotations to spans that capture LLM responses.
 * Figure 7.12 shows how to add an annotation to a span with an LLM response.

 <img width="550" height="350" alt="image" src="https://github.com/user-attachments/assets/f8717b45-c0b4-42db-822e-a8ccf072f286" />
 <img width="550" height="350" alt="image" src="https://github.com/user-attachments/assets/a8426b65-a8e6-43cf-9b1f-da101a5d1731" />
 <img width="1000" height="350" alt="image" src="https://github.com/user-attachments/assets/fea4fd8f-6514-4c12-85c2-ec18cff54fe4" />

* Annotations let internal reviewers (developers, QA, domain experts) attach structured labels to specific spans or traces, marking things like “incorrect tool selection,” “good response,” “needs review,” or any custom label that fits your evaluation needs.
 * These annotations get stored alongside the trace data and become queryable signals you can use later.

* The payoff is that annotations turn ad hoc judgment into structured data.
 * A developer noticing that the agent picked the wrong tool can flag the span, and later you can pull every span flagged with that label, compare them against the unflagged spans, and look for patterns (does it happen on long prompts, with specific tools, after certain types of user queries).
 * Filtering the trace dashboard by annotation lets you crossreference quality labels against operational metrics like latency, cost, and token usage to see whether bad responses correlate with specific cost or performance patterns.

* This is also how informal review becomes a dataset over time.
 * Spans flagged “incorrect” across many sessions become a regression test set: rerun the agent against those inputs after a prompt change and see whether the new version handles them correctly.
 * Without annotation, the same observations live in Slack threads and meeting notes and never become reusable evaluation material.

* Incorporating the principles and patterns of evaluation and feedback into your agent development and production cycle not only improves the quality of those agents but also increases their robustness.
 * As a golden rule, you should never promote agents into production systems unless you employ evaluation and feedback patterns.



